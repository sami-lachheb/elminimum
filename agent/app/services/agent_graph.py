import logging
import os
import uuid
from typing import Dict, Any, List, Optional
from datetime import datetime

from langgraph.graph import StateGraph, START, END
from langgraph.checkpoint.sqlite.aio import AsyncSqliteSaver
from langchain_core.messages import AIMessage, HumanMessage, SystemMessage
from langchain_core.runnables import RunnableConfig
from langchain_openai import ChatOpenAI
from langsmith import traceable

from app.models.state import ChallengeAgentState
from app.services.parser import get_parser
from app.services.generator import get_generator
from app.services.ctfd_client import CTFdClient, CTFdAPIError
from app.services.output_manager import OutputManager
from app.utils.prompt_loader import load_prompts
from app.core.config import (
    OUTPUT_DIRECTORY, 
    CTFD_BASE_URL, 
    CTFD_API_TOKEN,
    OPENROUTER_MODEL,
    OPENROUTER_API_KEY,
    OPENROUTER_API_ENDPOINT,
    GENERATION_TIMEOUT
)

logger = logging.getLogger(__name__)



from app.models.schemas import ExtractedSpecs

@traceable
async def parse_node(state: ChallengeAgentState):
    """
    Node to parse requirements from user message.
    """
    logger.info("Entering parse_node")
    last_message = state["messages"][-1].content
    
    try:
        parser = get_parser()
        specs = parser.parse(last_message)
        
        return {
            "specs": specs.model_dump() if hasattr(specs, "model_dump") else specs.__dict__,
            "challenge_name": specs.challenge_name,
            "phase": "generating"
        }
    except Exception as e:
        logger.error(f"Error in parse_node: {str(e)}", exc_info=True)
        return {"error": f"Parsing failed: {str(e)}", "phase": "error"}

@traceable
async def generate_flag_node(state: ChallengeAgentState):
    """
    Node to programmatically generate a secure random flag and override parsed flag configurations.
    """
    logger.info("Entering generate_flag_node")
    if state.get("error"): return state
    
    try:
        # Override any parsed flag with a secure, randomized UUID flag
        random_flag = f"FLAG{{{uuid.uuid4().hex[:16]}}}"
        
        specs = state.get("specs", {})
        specs["flag"] = random_flag
        
        logger.info(f"Successfully generated secure flag: {random_flag}")
        return {
            "specs": specs
        }
    except Exception as e:
        logger.error(f"Error in generate_flag_node: {str(e)}", exc_info=True)
        return {"error": f"Flag generation failed: {str(e)}"}

@traceable
async def compose_node(state: ChallengeAgentState):
    """Node to generate docker-compose.yml."""
    logger.info("Entering compose_node")
    if state.get("error"): return state
    
    try:
        specs = ExtractedSpecs(**state["specs"])
        output_manager = OutputManager(output_directory=OUTPUT_DIRECTORY)
        generator = get_generator(output_manager)
        
        input_data = generator._prepare_input_data(specs)
        content, log = await generator.generate_docker_compose(input_data)
        
        return {
            "docker_compose": content,
            "api_logs": [log]
        }
    except Exception as e:
        logger.error(f"Error in compose_node: {str(e)}")
        return {"error": f"Docker Compose generation failed: {str(e)}"}

@traceable
async def dockerfile_node(state: ChallengeAgentState):
    """Node to generate Dockerfile."""
    logger.info("Entering dockerfile_node")
    if state.get("error"): return state
    
    try:
        specs = ExtractedSpecs(**state["specs"])
        output_manager = OutputManager(output_directory=OUTPUT_DIRECTORY)
        generator = get_generator(output_manager)
        
        input_data = generator._prepare_input_data(specs)
        content, log = await generator.generate_dockerfile(input_data)
        
        current_logs = state.get("api_logs", [])
        return {
            "dockerfile": content,
            "api_logs": current_logs + [log]
        }
    except Exception as e:
        logger.error(f"Error in dockerfile_node: {str(e)}")
        return {"error": f"Dockerfile generation failed: {str(e)}"}

@traceable
async def entrypoint_node(state: ChallengeAgentState):
    """Node to generate entrypoint.sh."""
    logger.info("Entering entrypoint_node")
    if state.get("error"): return state
    
    try:
        specs = ExtractedSpecs(**state["specs"])
        output_manager = OutputManager(output_directory=OUTPUT_DIRECTORY)
        generator = get_generator(output_manager)
        
        input_data = generator._prepare_input_data(specs)
        content, log = await generator.generate_entrypoint(input_data)
        
        current_logs = state.get("api_logs", [])
        return {
            "entrypoint": content,
            "api_logs": current_logs + [log]
        }
    except Exception as e:
        logger.error(f"Error in entrypoint_node: {str(e)}")
        return {"error": f"Entrypoint generation failed: {str(e)}"}

@traceable
async def finalize_node(state: ChallengeAgentState):
    """Node to save all files and finalize generation."""
    logger.info("Entering finalize_node")
    if state.get("error"): return state
    
    try:
        specs = ExtractedSpecs(**state["specs"])
        output_manager = OutputManager(output_directory=OUTPUT_DIRECTORY)
        generator = get_generator(output_manager)
        
        files = await generator.finalize_generation(
            specs=specs,
            docker_compose=state["docker_compose"],
            dockerfile=state["dockerfile"],
            entrypoint=state["entrypoint"],
            api_logs=state["api_logs"]
        )
        
        return {"files": files}
    except Exception as e:
        logger.error(f"Error in finalize_node: {str(e)}")
        return {"error": f"Finalization failed: {str(e)}"}

@traceable
async def register_node(state: ChallengeAgentState, config: RunnableConfig):
    """
    Node to register the challenge in CTFd.
    """
    logger.info("Entering register_node")
    if state.get("error"):
        return state
        
    specs_dict = state["specs"]
    files = state["files"]
    
    ctfd_client = CTFdClient(base_url=CTFD_BASE_URL, api_token=CTFD_API_TOKEN)
    
    try:
        # Map difficulty to point value
        difficulty_values = {"easy": 100, "medium": 200, "hard": 300}
        value = difficulty_values.get(specs_dict.get("difficulty", "easy").lower(), 100)
        
        # Create challenge
        challenge_data = ctfd_client.create_challenge(
            name=specs_dict["challenge_name"],
            description=specs_dict["description"],
            category=specs_dict["category"],
            value=value,
            challenge_type="standard",
            state="visible"
        )
        challenge_id = challenge_data['id']
        
        # Create metadata
        ctfd_client.create_scenario_metadata(
            challenge_id=challenge_id,
            extended_metadata={
                "source": "ai-generated",
                "generation_id": files['generation_id'],
                "challenge_path": files['challenge_path'],
                "is_built": False,
                "image_name": f"agent-challenge-{files['generation_id']}:latest",
                "metadata_path": files['challenge_path'],
                "thread_id": config["configurable"].get("thread_id")
            }
        )
        
        # Create flag
        flag_content = specs_dict.get("flag") or "FLAG{gen_placeholder}"
        ctfd_client.create_flag(
            challenge_id=challenge_id,
            content=flag_content,
            flag_type="static"
        )
        
        return {
            "challenge_id": challenge_id,
            "phase": "assistance",
            "messages": [AIMessage(content=f"Challenge '{state['challenge_name']}' has been successfully generated and registered in CTFd (ID: {challenge_id}). How can I help you with it?")]
        }
    except CTFdAPIError as e:
        logger.error(f"CTFd registration error: {str(e)}")
        return {"error": f"CTFd registration failed: {str(e)}", "phase": "error"}
    except Exception as e:
        logger.error(f"Unexpected error in register_node: {str(e)}", exc_info=True)
        return {"error": str(e), "phase": "error"}

@traceable
async def assist_node(state: ChallengeAgentState):
    """
    Node for post-generation assistance.
    """
    logger.info("Entering assist_node")
    if state.get("error"):
        return state

    # Initialize LLM
    llm = ChatOpenAI(
        model=OPENROUTER_MODEL,
        api_key=OPENROUTER_API_KEY,
        base_url=OPENROUTER_API_ENDPOINT,
        temperature=0.7,
        timeout=GENERATION_TIMEOUT,
        max_tokens=4096,
    )
    
    # Load prompt from YAML
    prompts = load_prompts()
    assistance_template = prompts["assistance"]["template"]
    
    # Prepare metadata payload excluding any flag strings
    import json
    specs = state.get("specs", {})
    files = state.get("files", {})
    
    metadata = {
        "challenge_name": specs.get("challenge_name", "Unknown"),
        "category": specs.get("category", "misc"),
        "difficulty": specs.get("difficulty", "medium"),
        "vulnerability_concept": specs.get("vulnerability_concept", "Vulnerable code architecture analysis."),
        "exposed_endpoints": files.get("exposed_endpoints", []),
        "generated_files": [
            {"path": "Dockerfile", "purpose": "Configures base system environment."},
            {"path": "docker-compose.yml", "purpose": "Orchestrates service networking."},
            {"path": "entrypoint.sh", "purpose": "Bootstraps target challenge listeners."}
        ]
    }
    metadata_str = json.dumps(metadata, indent=2)
    system_msg = SystemMessage(content=assistance_template.format(metadata=metadata_str))
    
    # Clean/Scrub raw flag strings from all prior conversational tape messages to prevent leakages
    flag_val = specs.get("flag", "FLAG_PLACEHOLDER")
    sanitized_messages = []
    for msg in state.get("messages", []):
        content = msg.content
        if isinstance(content, str) and flag_val in content:
            content = content.replace(flag_val, "[REDACTED_FLAG]")
        # Preserve message type and configure new clean content
        sanitized_messages.append(type(msg)(content=content, **{k: v for k, v in msg.__dict__.items() if k not in ['content', 'id']}))
        
    messages = [system_msg] + sanitized_messages
    
    response = await llm.ainvoke(messages)
    
    # Secondary Failsafe: Deterministic Output Scrubber
    if hasattr(response, "content") and isinstance(response.content, str):
        if flag_val in response.content:
            logger.warning("Failsafe: Intercepted raw flag string in tutor response. Scrubbing...")
            response.content = response.content.replace(flag_val, "[REDACTED_FLAG]")
            
    return {"messages": [response]}

def route_after_parse(state: ChallengeAgentState):
    if state.get("error"): return END
    return "flag generation"
 
def route_after_generation(state: ChallengeAgentState):
    if state.get("error"): return END
    return "ctfd registration"
 
def route_after_register(state: ChallengeAgentState):
    if state.get("error"): return END
    return "architect assistance"
 
def route_start(state: ChallengeAgentState):
    phase = state.get("phase")
    if phase == "assistance":
        return "architect assistance"
    return "requirements parsing"
 
# Build the graph
builder = StateGraph(ChallengeAgentState)
 
builder.add_node("requirements parsing", parse_node)
builder.add_node("flag generation", generate_flag_node)
builder.add_node("docker compose generation", compose_node)
builder.add_node("dockerfile generation", dockerfile_node)
builder.add_node("entrypoint generation", entrypoint_node)
builder.add_node("compiling generation", finalize_node)
builder.add_node("ctfd registration", register_node)
builder.add_node("architect assistance", assist_node)
 
builder.add_conditional_edges(START, route_start)
builder.add_conditional_edges("requirements parsing", route_after_parse)
builder.add_edge("flag generation", "docker compose generation")
builder.add_edge("docker compose generation", "dockerfile generation")
builder.add_edge("dockerfile generation", "entrypoint generation")
builder.add_edge("entrypoint generation", "compiling generation")
builder.add_conditional_edges("compiling generation", route_after_generation)
builder.add_conditional_edges("ctfd registration", route_after_register)
builder.add_edge("architect assistance", END)

def get_graph(checkpointer=None):
    return builder.compile(checkpointer=checkpointer)
