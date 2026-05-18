# Design Document: LangChain & LangGraph Learning Curriculum

## Overview

Create a production-grade learning curriculum that transforms the existing CTF challenge generator into an autonomous agent through incremental implementations. The curriculum maps directly to a 5-phase autonomous agent roadmap, using the existing codebase as the foundation and providing "small bites" mini-projects that build toward the long-term vision.

**Curriculum Philosophy**: Each module and mini-project is a working piece of the autonomous agent roadmap that can be deployed incrementally, bridging the gap between academic learning and production implementation.

**Roadmap Alignment**:
- **Phase 1** (Module 3): StateGraph workflow with validation loops and checkpointing
- **Phase 2** (Module 3): ReAct agent with dynamic tool selection
- **Phase 3** (Future): User profiling with database and analytics
- **Phase 4** (Module 3 Preview): Multi-agent orchestration with supervisor pattern
- **Phase 5** (Module 3 Preview): Conversation memory for iterative refinement

**Key Differentiators from v1.0**:
- **Production-First**: Every pattern includes production deployment considerations
- **Incremental Migration**: Mini-projects demonstrate step-by-step migration from deterministic to autonomous
- **Real Roadmap Implementation**: Capstone project delivers Phase 1-2 production-ready system
- **Observability Built-In**: LangSmith evaluation and monitoring throughout
- **Cost-Conscious**: Token budgets, caching, and cost optimization patterns

## Architecture

```mermaid
graph TD
    A[Existing Codebase Analysis] --> B[Concept Mapping]
    B --> C[Learning Modules]
    C --> D[Practical Exercises]
    
    E[External Resources] --> C
    
    C --> F[Module 1: LangChain Fundamentals]
    C --> G[Module 2: Advanced LangChain]
    C --> H[Module 3: LangGraph Introduction]
    C --> I[Module 4: Production Patterns]
    
    F --> J[Hands-on Labs]
    G --> J
    H --> J
    I --> J
    
    J --> K[Capstone Project]
```

## Learning Flow

```mermaid
sequenceDiagram
    participant Learner
    participant Codebase
    participant Theory
    participant Exercises
    
    Learner->>Codebase: Read existing implementation
    Codebase-->>Learner: Understand patterns
    Learner->>Theory: Study concepts
    Theory-->>Learner: Theoretical foundation
    Learner->>Exercises: Apply knowledge
    Exercises-->>Learner: Practical mastery
    Learner->>Codebase: Extend implementation
```

## Core Curriculum Structure

### Module 1: LangChain Fundamentals (Weeks 1-2)

**Mapped to Existing Code:**
- `agent/app/services/parser.py` - Basic chain construction
- `agent/app/services/generator.py` - Multiple chain patterns
- `agent/app/core/prompts.yaml` - Prompt engineering
- `agent/app/models/schemas.py` - Pydantic integration

**Learning Objectives:**
1. Understand LangChain architecture and components
2. Master prompt templates and variable injection
3. Work with LLM integrations (ChatOpenAI, OpenRouter)
4. Implement output parsers (JsonOutputParser)
5. Build LCEL chains (prompt | llm)

**Codebase Study Path:**

```python
# Study Order:
# 1. agent/app/core/config.py - Configuration patterns
# 2. agent/app/models/schemas.py - Pydantic models
# 3. agent/app/core/prompts.yaml - Prompt templates
# 4. agent/app/services/parser.py - Simple chain (parsing)
# 5. agent/app/services/generator.py - Complex chains (generation)
```

**Key Concepts from Codebase:**

```python
# Concept 1: LLM Initialization with Custom Endpoint
llm = ChatOpenAI(
    model=OPENROUTER_MODEL,
    api_key=OPENROUTER_API_KEY,
    base_url=OPENROUTER_API_ENDPOINT,  # Custom endpoint
    temperature=0.2,
    max_tokens=GENERATOR_MAX_TOKENS,
    timeout=GENERATION_TIMEOUT,
)

# Concept 2: Prompt Template with Variables
prompt_template = PromptTemplate(
    input_variables=["user_prompt"],
    template="Extract CTF challenge specifications from: {user_prompt}"
)

# Concept 3: LCEL Chain Construction
chain = prompt_template | llm

# Concept 4: Synchronous Invocation
response = chain.invoke({"user_prompt": prompt})

# Concept 5: Async Invocation
response = await chain.ainvoke(input_data)

# Concept 6: Output Parsing with Pydantic
output_parser = JsonOutputParser(pydantic_object=ExtractedSpecs)
```

**External Resources Needed:**
- LangChain official documentation: Core concepts
- LangChain Expression Language (LCEL) guide
- Prompt engineering best practices
- Pydantic documentation for structured outputs

**Practical Exercises:**

1. **Exercise 1.1: Modify Existing Parser**
   - Change parser temperature and observe output variations
   - Add new field to ExtractedSpecs (e.g., difficulty_level)
   - Update prompt template to extract new field
   - Validate with existing test suite

2. **Exercise 1.2: Create New Chain**
   - Build a validation chain that checks generated files
   - Use existing generator output as input
   - Return validation results as structured JSON
   - Integrate with existing API endpoint

3. **Exercise 1.3: Prompt Engineering**
   - Experiment with different prompt formats in prompts.yaml
   - Compare few-shot vs zero-shot prompting
   - Measure accuracy of port number extraction
   - Document findings in learning journal

### Module 2: Advanced LangChain Patterns (Weeks 3-4)

**Mapped to Existing Code:**
- `agent/app/services/generator.py` - Async patterns, retry logic
- `agent/app/api/v1/routes/generation.py` - API integration
- `agent/app/services/output_manager.py` - File operations

**Learning Objectives:**
1. Master async/await patterns with LangChain
2. Implement retry logic and error handling
3. Integrate LangSmith for observability
4. Handle streaming responses
5. Manage conversation memory and context

**Codebase Study Path:**

```python
# Study Order:
# 1. Retry decorator in generator.py
# 2. Async chain invocation patterns
# 3. LangSmith tracing configuration
# 4. Error handling in generation.py
# 5. Response metadata extraction
```

**Key Concepts from Codebase:**

```python
# Concept 1: Retry Logic with Tenacity
@retry(
    stop=stop_after_attempt(3),
    wait=wait_exponential(multiplier=1, min=2, max=10),
    retry=retry_if_exception_type((TimeoutError, ConnectionError)),
    reraise=True,
)
async def generate(self, specs: ExtractedSpecs):
    # Generation logic with automatic retries

# Concept 2: LangSmith Tracing
os.environ["LANGCHAIN_TRACING_V2"] = "true"
os.environ["LANGCHAIN_PROJECT"] = "ctf-generator"
self.llm = self.llm.with_config({"run_name": "ctf_file_generation"})

# Concept 3: Response Metadata Extraction
if hasattr(response, "response_metadata"):
    usage = response.response_metadata.get("token_usage", {})
    token_counts = {
        "prompt_tokens": usage.get("prompt_tokens"),
        "completion_tokens": usage.get("completion_tokens"),
        "total_tokens": usage.get("total_tokens"),
    }

# Concept 4: Multiple Async Chain Invocations
docker_compose_chain = self.docker_compose_template | self.llm
dockerfile_chain = self.dockerfile_template | self.llm
entrypoint_chain = self.entrypoint_template | self.llm

docker_compose_response = await docker_compose_chain.ainvoke(input_data)
dockerfile_response = await dockerfile_chain.ainvoke(input_data)
entrypoint_response = await entrypoint_chain.ainvoke(input_data)

# Concept 5: Content Extraction Pattern
content = (
    response.content
    if hasattr(response, "content")
    else str(response)
)
```

**External Resources Needed:**
- LangChain async patterns documentation
- Tenacity retry library documentation
- LangSmith observability guide
- FastAPI + LangChain integration patterns
- Token usage optimization strategies

**Practical Exercises:**

2. **Exercise 2.1: Parallel Chain Execution**
   - Refactor generator to run all three chains in parallel
   - Use asyncio.gather() for concurrent execution
   - Measure performance improvement
   - Handle partial failures gracefully

3. **Exercise 2.2: Streaming Responses**
   - Implement streaming for long-running generations
   - Use Server-Sent Events (SSE) in FastAPI
   - Stream token-by-token output to frontend
   - Add progress indicators

4. **Exercise 2.3: Advanced Error Handling**
   - Create custom exception hierarchy
   - Implement circuit breaker pattern
   - Add fallback chains for failures
   - Log errors to LangSmith

5. **Exercise 2.4: Token Usage Optimization**
   - Analyze token usage patterns from metadata
   - Implement token counting before API calls
   - Add budget limits per request
   - Create cost estimation endpoint

### Module 3: Autonomous Agent Foundations with LangGraph (Weeks 5-6)

**Maps to Roadmap Phases 1-2: State Management + ReAct Agent**

**Learning Objectives:**
1. Understand StateGraph for workflow orchestration (Phase 1)
2. Implement ReAct agent with tool selection (Phase 2)
3. Build conditional routing and validation loops
4. Manage state persistence with checkpointing
5. Create supervisor pattern for multi-agent orchestration (Phase 4 preview)

**Autonomous Agent Patterns:**

```python
# PHASE 1: StateGraph for Workflow Orchestration
from typing import TypedDict, Annotated, Sequence
from langgraph.graph import StateGraph, END
from langgraph.checkpoint.memory import MemorySaver

# Concept 1: State Definition with Reducers
class GenerationState(TypedDict):
    prompt: str
    specs: dict
    docker_compose: str
    dockerfile: str
    entrypoint: str
    validation_results: dict
    retry_count: int
    messages: Annotated[Sequence[str], "append"]  # Reducer: append messages

# Concept 2: Node Functions (Pure State Transformations)
async def parse_node(state: GenerationState) -> GenerationState:
    """Parse prompt and extract specs."""
    specs = await parser.parse(state["prompt"])
    return {
        "specs": specs.dict(),
        "messages": [f"Parsed specs: {specs.challenge_name}"]
    }

async def generate_node(state: GenerationState) -> GenerationState:
    """Generate files from specs."""
    files = await generator.generate(state["specs"])
    return {
        "docker_compose": files["docker_compose"],
        "dockerfile": files["dockerfile"],
        "entrypoint": files["entrypoint"],
        "messages": [f"Generated {len(files)} files"]
    }

async def validate_node(state: GenerationState) -> GenerationState:
    """Validate generated files."""
    results = await validator.validate_all(
        state["docker_compose"],
        state["dockerfile"],
        state["entrypoint"]
    )
    return {
        "validation_results": results,
        "messages": [f"Validation: {'passed' if results['is_valid'] else 'failed'}"]
    }

# Concept 3: Conditional Routing (Decision Logic)
def should_retry(state: GenerationState) -> str:
    """Decide whether to retry generation based on validation."""
    if state["validation_results"]["is_valid"]:
        return "end"
    elif state["retry_count"] < 3:
        return "generate"
    else:
        return "error"

async def increment_retry(state: GenerationState) -> GenerationState:
    """Increment retry counter before regeneration."""
    return {
        "retry_count": state["retry_count"] + 1,
        "messages": [f"Retry attempt {state['retry_count'] + 1}"]
    }

# Concept 4: Graph Construction (Phase 1 Pattern)
workflow = StateGraph(GenerationState)

# Add nodes
workflow.add_node("parse", parse_node)
workflow.add_node("generate", generate_node)
workflow.add_node("validate", validate_node)
workflow.add_node("increment_retry", increment_retry)

# Add edges
workflow.set_entry_point("parse")
workflow.add_edge("parse", "generate")
workflow.add_edge("generate", "validate")

# Add conditional edge with retry loop
workflow.add_conditional_edges(
    "validate",
    should_retry,
    {
        "end": END,
        "generate": "increment_retry",
        "error": "error_handler"
    }
)
workflow.add_edge("increment_retry", "generate")

# Concept 5: Checkpointing for State Persistence
memory = MemorySaver()
app = workflow.compile(checkpointer=memory)

# Concept 6: Graph Execution with Thread ID
config = {"configurable": {"thread_id": "user-123-session-1"}}
result = await app.ainvoke(
    {
        "prompt": "Create a web challenge on port 8080",
        "retry_count": 0,
        "messages": []
    },
    config=config
)

# Resume from checkpoint
resumed_result = await app.ainvoke(None, config=config)
```

```python
# PHASE 2: ReAct Agent with Tool Selection
from langchain.agents import AgentExecutor, create_react_agent
from langchain.tools import StructuredTool
from pydantic import BaseModel, Field

# Concept 7: Tool Definition with Pydantic Schemas
class ParseInput(BaseModel):
    prompt: str = Field(description="Natural language challenge description")

class GenerateInput(BaseModel):
    specs: dict = Field(description="Extracted challenge specifications")

class ValidateInput(BaseModel):
    docker_compose: str = Field(description="Docker Compose YAML content")
    dockerfile: str = Field(description="Dockerfile content")
    entrypoint: str = Field(description="Entrypoint script content")

# Concept 8: Tool Abstraction (Wrapping Existing Services)
parse_tool = StructuredTool.from_function(
    func=parser.parse,
    name="parse_challenge",
    description="Extract structured specifications from natural language prompt",
    args_schema=ParseInput
)

generate_tool = StructuredTool.from_function(
    func=generator.generate,
    name="generate_files",
    description="Generate docker-compose.yml, Dockerfile, and entrypoint.sh from specs",
    args_schema=GenerateInput
)

validate_tool = StructuredTool.from_function(
    func=validator.validate_all,
    name="validate_files",
    description="Validate syntax of generated deployment files",
    args_schema=ValidateInput
)

tools = [parse_tool, generate_tool, validate_tool]

# Concept 9: ReAct Agent Construction
from langchain.prompts import PromptTemplate

react_prompt = PromptTemplate.from_template("""
You are a CTF challenge deployment assistant. Use tools to:
1. Parse user prompts into structured specs
2. Generate deployment files from specs
3. Validate generated files

Available tools: {tools}
Tool names: {tool_names}

Question: {input}
Thought: {agent_scratchpad}
""")

agent = create_react_agent(llm, tools, react_prompt)
agent_executor = AgentExecutor(agent=agent, tools=tools, verbose=True)

# Concept 10: Agent Execution (Dynamic Tool Selection)
result = await agent_executor.ainvoke({
    "input": "Create a web challenge on port 8080 using nginx"
})
# Agent autonomously decides: parse_challenge → generate_files → validate_files
```

```python
# PHASE 4 PREVIEW: Supervisor Pattern for Multi-Agent Orchestration
from langgraph.graph import StateGraph, END
from typing import Literal

# Concept 11: Specialized Agent Nodes
async def parser_agent(state: GenerationState) -> GenerationState:
    """Specialized agent for parsing prompts."""
    # Uses parser-specific LLM with optimized prompts
    return await parse_node(state)

async def generator_agent(state: GenerationState) -> GenerationState:
    """Specialized agent for file generation."""
    # Uses generator-specific LLM (e.g., code-focused model)
    return await generate_node(state)

async def validator_agent(state: GenerationState) -> GenerationState:
    """Specialized agent for validation."""
    # Uses validator-specific logic (syntax checkers)
    return await validate_node(state)

# Concept 12: Supervisor Agent (Routing Logic)
async def supervisor_agent(state: GenerationState) -> Literal["parser", "generator", "validator", "end"]:
    """Supervisor decides which specialist agent to invoke next."""
    if "specs" not in state or not state["specs"]:
        return "parser"
    elif "docker_compose" not in state or not state["docker_compose"]:
        return "generator"
    elif "validation_results" not in state:
        return "validator"
    elif state["validation_results"]["is_valid"]:
        return "end"
    elif state["retry_count"] < 3:
        return "generator"  # Retry generation
    else:
        return "end"  # Max retries exceeded

# Concept 13: Multi-Agent Graph Construction
workflow = StateGraph(GenerationState)

# Add specialist agents
workflow.add_node("parser", parser_agent)
workflow.add_node("generator", generator_agent)
workflow.add_node("validator", validator_agent)

# Add supervisor routing
workflow.set_entry_point("supervisor")
workflow.add_conditional_edges(
    "supervisor",
    supervisor_agent,
    {
        "parser": "parser",
        "generator": "generator",
        "validator": "validator",
        "end": END
    }
)

# All agents return to supervisor
workflow.add_edge("parser", "supervisor")
workflow.add_edge("generator", "supervisor")
workflow.add_edge("validator", "supervisor")

app = workflow.compile()
```

**External Resources Needed:**
- LangGraph official documentation (https://langchain-ai.github.io/langgraph/)
- LangGraph tutorials: StateGraph, conditional routing, checkpointing
- ReAct agent pattern documentation
- LangChain agents and tools guide
- Supervisor pattern examples
- Memory systems documentation (Phase 5 preview)

**Mini-Projects (Small Bites from Long-Term Vision):**

**Mini-Project 3.1: Phase 1 - StateGraph Migration**
- **Goal**: Convert existing parser→generator→validator flow to StateGraph
- **Time**: 4-6 hours
- **Deliverables**:
  - Define `GenerationState` TypedDict with all workflow state
  - Implement parse, generate, validate as pure node functions
  - Build linear graph: parse → generate → validate → END
  - Add checkpointing with MemorySaver
  - Compare performance with existing implementation
- **Success Criteria**:
  - Graph produces identical output to existing flow
  - State persists across invocations with thread_id
  - All tests pass with StateGraph implementation

**Mini-Project 3.2: Phase 1 - Validation Retry Loop**
- **Goal**: Add conditional routing for automatic validation retries
- **Time**: 3-4 hours
- **Deliverables**:
  - Implement `should_retry()` conditional routing function
  - Add `increment_retry` node to track retry attempts
  - Create validation loop: validate → (fail) → increment_retry → generate
  - Add max retry limit (3 attempts)
  - Log retry attempts to LangSmith
- **Success Criteria**:
  - Invalid files trigger automatic regeneration
  - Retry count increments correctly
  - Max retries prevent infinite loops
  - LangSmith traces show retry flow

**Mini-Project 3.3: Phase 2 - ReAct Agent with Tool Ecosystem**
- **Goal**: Build ReAct agent with dynamic tool selection
- **Time**: 5-7 hours
- **Deliverables**:
  - Wrap parser, generator, validator as StructuredTools
  - Define Pydantic schemas for tool inputs
  - Create ReAct agent with tool ecosystem
  - Implement agent executor with verbose logging
  - Test agent's autonomous tool selection
- **Success Criteria**:
  - Agent autonomously selects correct tool sequence
  - Tools execute successfully with proper inputs
  - Agent handles tool errors gracefully
  - Verbose logs show reasoning process

**Mini-Project 3.4: Phase 4 Preview - Supervisor Agent Routing**
- **Goal**: Implement supervisor pattern with specialized agents
- **Time**: 6-8 hours
- **Deliverables**:
  - Create specialized parser, generator, validator agents
  - Implement supervisor routing logic
  - Build multi-agent graph with supervisor coordination
  - Add agent-specific LLM configurations
  - Visualize agent interactions with LangSmith
- **Success Criteria**:
  - Supervisor correctly routes to specialist agents
  - Each specialist uses optimized configuration
  - Agent handoffs preserve state correctly
  - LangSmith shows multi-agent trace

**Mini-Project 3.5: Phase 5 Preview - Conversation Memory**
- **Goal**: Add conversation history for iterative refinement
- **Time**: 4-5 hours
- **Deliverables**:
  - Implement ConversationTokenBufferMemory
  - Add message history to GenerationState
  - Support multi-turn conversations (refine previous generation)
  - Add memory summarization for long conversations
  - Test iterative refinement workflow
- **Success Criteria**:
  - Agent remembers previous generations
  - User can request modifications to previous output
  - Memory stays within token limits
  - Summarization preserves key context

**Practical Exercises:**

3. **Exercise 3.1: Convert Existing Flow to LangGraph**
   - Refactor parser → generator → validator flow as graph
   - Define GenerationState TypedDict
   - Implement parse, generate, validate nodes
   - Add linear edges between nodes
   - Compare with existing implementation

4. **Exercise 3.2: Add Validation Loop**
   - Implement conditional routing after validation
   - Retry generation if validation fails
   - Track retry count in state
   - Add maximum retry limit
   - Log retry attempts to LangSmith

5. **Exercise 3.3: Human-in-the-Loop**
   - Add approval node after generation
   - Pause graph execution for human review
   - Allow manual edits to generated files
   - Resume graph with updated state
   - Implement approval timeout

6. **Exercise 3.4: Multi-Agent Workflow**
   - Create specialist agents (parser, generator, validator)
   - Implement agent handoff pattern
   - Add supervisor agent for coordination
   - Track which agent handled each step
   - Visualize agent interactions

### Module 4: Production Patterns & Deployment (Weeks 7-8)

**Mapped to Existing Code + Production Extensions**

**Learning Objectives:**
1. Implement production-grade error handling and observability
2. Add streaming responses with Server-Sent Events (SSE)
3. Optimize performance with caching (Redis) and cost control
4. Integrate LangSmith for evaluation and monitoring
5. Deploy LangChain/LangGraph applications with health checks

**Codebase Study Path:**

```python
# Study Order:
# 1. Error handling in generation.py
# 2. Logging patterns throughout codebase
# 3. Configuration management in config.py
# 4. API integration patterns
# 5. Testing strategies in tests/
```

**Key Concepts from Codebase:**

```python
# Concept 1: Singleton Pattern for LLM Instances
_generator_instance: Optional[FileGenerator] = None

def get_generator(output_manager: OutputManager) -> FileGenerator:
    """Get or create the global generator instance."""
    global _generator_instance
    if _generator_instance is None:
        _generator_instance = FileGenerator(output_manager)
    return _generator_instance

# Concept 2: Dependency Injection with FastAPI
def get_output_manager() -> OutputManager:
    """Factory function for OutputManager dependency injection."""
    return OutputManager(output_directory=OUTPUT_DIRECTORY)

@router.post("/generate", response_model=GenerationResponse)
async def generate_files(
    request: GenerationRequest,
    output_manager: OutputManager = Depends(get_output_manager)
):
    # Endpoint logic

# Concept 3: Structured Logging
logger.info(
    f"[{request_id}] [{files['generation_id']}] Successfully generated all files"
)

# Concept 4: API Logs for Debugging
api_logs.append({
    "file_type": "docker-compose",
    "prompt_text": docker_compose_prompt,
    "response_content": docker_compose_content,
    "timestamp": timestamp_dc,
    "model": OPENROUTER_MODEL,
    "token_counts": token_counts_dc,
})

# Concept 5: Configuration from Environment
OPENROUTER_API_KEY = os.getenv("OPENROUTER_API_KEY")
if not OPENROUTER_API_KEY:
    raise ValueError("OPENROUTER_API_KEY environment variable is not set")
```

**Production Patterns (New Concepts):**

```python
# PRODUCTION PATTERN 1: Streaming Responses with SSE
from fastapi.responses import StreamingResponse
from langchain.callbacks.streaming_stdout import StreamingStdOutCallbackHandler

async def stream_generation(prompt: str):
    """Stream generation progress to client."""
    async for chunk in agent_executor.astream({"input": prompt}):
        if "output" in chunk:
            yield f"data: {json.dumps({'type': 'output', 'content': chunk['output']})}\n\n"
        elif "intermediate_steps" in chunk:
            yield f"data: {json.dumps({'type': 'progress', 'step': chunk['intermediate_steps']})}\n\n"

@router.post("/generate/stream")
async def generate_files_stream(request: GenerationRequest):
    """Stream generation progress using Server-Sent Events."""
    return StreamingResponse(
        stream_generation(request.prompt),
        media_type="text/event-stream"
    )

# PRODUCTION PATTERN 2: Redis Caching for Responses
from redis import asyncio as aioredis
import hashlib

redis_client = aioredis.from_url("redis://localhost:6379")

async def get_cached_generation(prompt: str) -> Optional[dict]:
    """Retrieve cached generation result."""
    cache_key = f"gen:{hashlib.sha256(prompt.encode()).hexdigest()}"
    cached = await redis_client.get(cache_key)
    if cached:
        return json.loads(cached)
    return None

async def cache_generation(prompt: str, result: dict, ttl: int = 3600):
    """Cache generation result with TTL."""
    cache_key = f"gen:{hashlib.sha256(prompt.encode()).hexdigest()}"
    await redis_client.setex(cache_key, ttl, json.dumps(result))

@router.post("/generate")
async def generate_files_cached(request: GenerationRequest):
    """Generate files with caching."""
    # Check cache first
    cached = await get_cached_generation(request.prompt)
    if cached:
        return GenerationResponse(**cached)
    
    # Generate and cache
    result = await generator.generate(request.prompt)
    await cache_generation(request.prompt, result)
    return GenerationResponse(**result)

# PRODUCTION PATTERN 3: LangSmith Evaluation and Monitoring
from langsmith import Client
from langsmith.evaluation import evaluate

langsmith_client = Client()

# Define evaluator
def correctness_evaluator(run, example):
    """Evaluate generation correctness."""
    output = run.outputs["docker_compose"]
    # Check if output is valid YAML
    try:
        yaml.safe_load(output)
        return {"score": 1.0, "key": "yaml_valid"}
    except:
        return {"score": 0.0, "key": "yaml_valid"}

# Run evaluation
dataset_name = "ctf-generator-test-cases"
results = evaluate(
    lambda inputs: agent_executor.invoke(inputs),
    data=dataset_name,
    evaluators=[correctness_evaluator],
    experiment_prefix="ctf-gen-eval"
)

# PRODUCTION PATTERN 4: Cost Optimization with Token Limits
from langchain.callbacks import get_openai_callback

async def generate_with_budget(prompt: str, max_tokens: int = 5000):
    """Generate with token budget enforcement."""
    with get_openai_callback() as cb:
        result = await agent_executor.ainvoke({"input": prompt})
        
        if cb.total_tokens > max_tokens:
            raise ValueError(f"Token budget exceeded: {cb.total_tokens} > {max_tokens}")
        
        return {
            "result": result,
            "cost": cb.total_cost,
            "tokens": cb.total_tokens
        }

# PRODUCTION PATTERN 5: Health Checks and Observability
from fastapi import status

@router.get("/health")
async def health_check():
    """Comprehensive health check."""
    checks = {
        "api": "healthy",
        "llm": await check_llm_health(),
        "redis": await check_redis_health(),
        "langsmith": await check_langsmith_health()
    }
    
    all_healthy = all(v == "healthy" for v in checks.values())
    status_code = status.HTTP_200_OK if all_healthy else status.HTTP_503_SERVICE_UNAVAILABLE
    
    return JSONResponse(
        content={"status": "healthy" if all_healthy else "degraded", "checks": checks},
        status_code=status_code
    )

async def check_llm_health() -> str:
    """Check LLM provider availability."""
    try:
        await llm.ainvoke("test")
        return "healthy"
    except:
        return "unhealthy"

# PRODUCTION PATTERN 6: Async Patterns Throughout
import asyncio

async def generate_all_files_parallel(specs: dict):
    """Generate all files in parallel for performance."""
    tasks = [
        generator.generate_docker_compose(specs),
        generator.generate_dockerfile(specs),
        generator.generate_entrypoint(specs)
    ]
    
    results = await asyncio.gather(*tasks, return_exceptions=True)
    
    # Handle partial failures
    docker_compose, dockerfile, entrypoint = results
    if isinstance(docker_compose, Exception):
        raise docker_compose
    
    return {
        "docker_compose": docker_compose,
        "dockerfile": dockerfile,
        "entrypoint": entrypoint
    }

# PRODUCTION PATTERN 7: Security - Input Validation
from pydantic import validator, Field

class SecureGenerationRequest(BaseModel):
    prompt: str = Field(..., min_length=10, max_length=2000)
    
    @validator("prompt")
    def validate_prompt(cls, v):
        """Prevent prompt injection attacks."""
        # Check for suspicious patterns
        suspicious_patterns = [
            "ignore previous instructions",
            "system:",
            "assistant:",
            "<|im_start|>",
            "<|im_end|>"
        ]
        
        for pattern in suspicious_patterns:
            if pattern.lower() in v.lower():
                raise ValueError(f"Suspicious pattern detected: {pattern}")
        
        return v

# PRODUCTION PATTERN 8: Checkpointing for Resumable Workflows
from langgraph.checkpoint.postgres import PostgresSaver

# Use PostgreSQL for production checkpointing
postgres_saver = PostgresSaver.from_conn_string(
    "postgresql://user:pass@localhost:5432/checkpoints"
)

app = workflow.compile(checkpointer=postgres_saver)

# Resume interrupted workflow
config = {"configurable": {"thread_id": "user-123-session-1"}}
result = await app.ainvoke(None, config=config)  # Resumes from last checkpoint
```

**External Resources Needed:**
- LangChain production deployment guide (https://python.langchain.com/docs/guides/deployment)
- FastAPI streaming with SSE (https://fastapi.tiangolo.com/advanced/custom-response/)
- Redis caching patterns (https://redis.io/docs/manual/patterns/)
- LangSmith evaluation guide (https://docs.smith.langchain.com/evaluation)
- Tenacity retry patterns (https://tenacity.readthedocs.io/)
- Security best practices for LLM applications

**Mini-Projects (Production-Ready Features):**

**Mini-Project 4.1: Streaming Responses with SSE**
- **Goal**: Add real-time progress updates during generation
- **Time**: 4-5 hours
- **Deliverables**:
  - Implement FastAPI SSE endpoint for streaming
  - Add streaming callbacks to LangChain chains
  - Stream intermediate steps (parsing, generating, validating)
  - Update frontend to consume SSE stream
  - Add progress indicators in UI
- **Success Criteria**:
  - Client receives real-time updates during generation
  - Stream closes properly on completion/error
  - Frontend displays progress correctly
  - No memory leaks from unclosed streams

**Mini-Project 4.2: Redis Caching Layer**
- **Goal**: Reduce costs and latency with intelligent caching
- **Time**: 3-4 hours
- **Deliverables**:
  - Set up Redis container in docker-compose
  - Implement cache key generation (hash of prompt)
  - Add cache lookup before generation
  - Cache successful generations with TTL
  - Add cache hit/miss metrics
- **Success Criteria**:
  - Identical prompts return cached results instantly
  - Cache hit rate >30% in testing
  - TTL expires old entries correctly
  - Cache misses don't impact performance

**Mini-Project 4.3: LangSmith Evaluation Pipeline**
- **Goal**: Automated quality evaluation and monitoring
- **Time**: 5-6 hours
- **Deliverables**:
  - Create test dataset in LangSmith
  - Implement correctness evaluators (YAML validity, Dockerfile syntax)
  - Run evaluation pipeline on test cases
  - Set up automated evaluation on deployment
  - Create evaluation dashboard
- **Success Criteria**:
  - Evaluation runs automatically on new versions
  - Correctness score >90% on test dataset
  - Regressions detected before deployment
  - Dashboard shows evaluation trends

**Mini-Project 4.4: Cost Optimization with Token Budgets**
- **Goal**: Control costs with token limits and monitoring
- **Time**: 3-4 hours
- **Deliverables**:
  - Implement token counting before API calls
  - Add per-request token budget enforcement
  - Track token usage per user/session
  - Add cost estimation endpoint
  - Create cost monitoring dashboard
- **Success Criteria**:
  - Requests exceeding budget are rejected
  - Token usage tracked accurately
  - Cost estimates within 5% of actual
  - Dashboard shows cost trends

**Mini-Project 4.5: Health Checks and Observability**
- **Goal**: Production-ready health monitoring
- **Time**: 3-4 hours
- **Deliverables**:
  - Implement comprehensive /health endpoint
  - Check LLM provider availability
  - Check Redis connectivity
  - Check LangSmith connectivity
  - Add structured logging with correlation IDs
- **Success Criteria**:
  - Health endpoint returns detailed status
  - Degraded services detected correctly
  - Logs are structured JSON
  - Correlation IDs trace requests end-to-end

**Practical Exercises:**

4. **Exercise 4.1: Implement Response Caching**
   - Add Redis cache for identical prompts
   - Cache parsed specs and generated files
   - Implement cache invalidation strategy
   - Measure cache hit rate
   - Compare response times

5. **Exercise 4.2: Add Rate Limiting**
   - Implement per-user rate limits
   - Add token budget tracking
   - Create quota management system
   - Return 429 errors when exceeded
   - Add rate limit headers to responses

6. **Exercise 4.3: Comprehensive Testing**
   - Write property-based tests with Hypothesis
   - Test prompt injection vulnerabilities
   - Add integration tests for full workflow
   - Mock LLM responses for deterministic tests
   - Measure test coverage

7. **Exercise 4.4: Observability Dashboard**
   - Integrate LangSmith for tracing
   - Add custom metrics (latency, tokens, costs)
   - Create Grafana dashboard
   - Set up alerts for failures
   - Track model performance over time

8. **Exercise 4.5: Multi-Model Support**
   - Add support for multiple LLM providers
   - Implement model routing based on task
   - Add fallback models for failures
   - Compare model performance
   - Optimize cost vs quality tradeoffs

## Capstone Project: Production-Grade Autonomous Agent (Phase 1-2 Implementation)

**Project Goal:** Transform the existing CTF challenge generator into a production-ready autonomous agent implementing Phases 1-2 of the roadmap.

**Roadmap Alignment:**
- **Phase 1**: StateGraph workflow with validation loops
- **Phase 2**: ReAct agent with dynamic tool selection
- **Production**: Streaming, caching, monitoring, deployment

**Requirements:**

### 1. Phase 1: StateGraph Workflow (Core Architecture)

**1.1 State Management**
- Convert linear flow to LangGraph StateGraph
- Define comprehensive GenerationState with all workflow data
- Implement parse, generate, validate as pure node functions
- Add checkpointing with PostgreSQL for production persistence
- Support workflow resumption after interruptions

**1.2 Validation Loop with Automatic Retries**
- Implement conditional routing based on validation results
- Add automatic regeneration on validation failures
- Track retry count and enforce max retry limit (3 attempts)
- Log retry attempts to LangSmith with detailed traces
- Preserve state across retry iterations

**1.3 Workflow Visualization**
- Generate Mermaid diagrams of workflow graph
- Add LangSmith tracing for all node executions
- Visualize conditional routing decisions
- Track state transitions through workflow

### 2. Phase 2: ReAct Agent with Tool Ecosystem

**2.1 Tool Abstraction**
- Wrap parser, generator, validator as StructuredTools
- Define Pydantic schemas for all tool inputs/outputs
- Add tool descriptions for agent reasoning
- Implement error handling within tools
- Add tool execution logging

**2.2 ReAct Agent Construction**
- Create ReAct agent with tool ecosystem
- Implement agent executor with verbose logging
- Add reasoning trace capture
- Support multi-step tool sequences
- Handle tool execution failures gracefully

**2.3 Dynamic Tool Selection**
- Agent autonomously selects correct tool sequence
- Support alternative tool paths based on context
- Add tool selection metrics (accuracy, efficiency)
- Optimize tool selection prompts

### 3. Advanced Features (Production Extensions)

**3.1 Streaming Responses**
- Implement FastAPI SSE endpoint for real-time updates
- Stream intermediate steps (parsing, generating, validating)
- Add progress indicators (percentage, current step)
- Handle stream interruptions and reconnections
- Close streams properly on completion/error

**3.2 Response Caching**
- Set up Redis container in docker-compose
- Implement intelligent cache key generation
- Cache successful generations with configurable TTL
- Add cache hit/miss metrics
- Implement cache invalidation strategy

**3.3 Multi-Model Support**
- Support multiple LLM providers (OpenRouter, OpenAI, Anthropic)
- Implement model routing based on task type
- Add fallback models for provider failures
- Compare model performance (quality, cost, latency)
- Optimize cost vs quality tradeoffs

**3.4 Cost Optimization**
- Implement token counting before API calls
- Add per-request token budget enforcement
- Track token usage per user/session
- Create cost estimation endpoint
- Add cost monitoring dashboard

### 4. Observability (LangSmith Integration)

**4.1 Tracing**
- Integrate LangSmith for all chains and agents
- Add custom run names for different operations
- Track token usage and costs per operation
- Capture intermediate steps and reasoning
- Add correlation IDs for request tracing

**4.2 Evaluation**
- Create test dataset in LangSmith
- Implement automated evaluators:
  - YAML syntax correctness
  - Dockerfile validity
  - Entrypoint script correctness
  - Port mapping accuracy
  - Base image appropriateness
- Run evaluation pipeline on deployments
- Track evaluation metrics over time

**4.3 Monitoring**
- Add custom metrics (latency, success rate, retry rate)
- Create monitoring dashboard
- Set up alerts for failures and degraded performance
- Track model performance trends
- Monitor cost trends

### 5. Comprehensive Testing

**5.1 Unit Tests**
- Test all node functions in isolation
- Test conditional routing logic
- Test tool execution with mocked LLMs
- Test state transformations
- Test error handling paths

**5.2 Integration Tests**
- Test complete StateGraph execution
- Test ReAct agent with real tools
- Test validation retry loop
- Test checkpointing and resumption
- Test streaming responses

**5.3 Property-Based Tests**
- Test workflow invariants with Hypothesis
- Test state consistency across retries
- Test tool selection correctness
- Test cache correctness
- Test cost budget enforcement

**5.4 Load Testing**
- Test concurrent request handling
- Test cache performance under load
- Test streaming with multiple clients
- Measure latency at different loads
- Identify bottlenecks

**5.5 Security Testing**
- Test prompt injection prevention
- Test input validation
- Test output sanitization
- Test secrets management
- Test rate limiting

### 6. Documentation

**6.1 Architecture Documentation**
- System architecture diagram (Mermaid)
- StateGraph workflow diagram
- ReAct agent tool ecosystem diagram
- Sequence diagrams for main flows
- Component interaction diagrams

**6.2 API Documentation**
- OpenAPI/Swagger specification
- Endpoint descriptions with examples
- Request/response schemas
- Error response formats
- Rate limiting documentation

**6.3 Deployment Guide**
- Docker Compose setup instructions
- Environment variable configuration
- Redis setup and configuration
- PostgreSQL checkpointing setup
- LangSmith integration setup
- Health check endpoints

**6.4 Troubleshooting Guide**
- Common errors and solutions
- Debugging with LangSmith traces
- Cache troubleshooting
- Performance optimization tips
- Cost optimization strategies

**6.5 Performance Tuning Guide**
- Model selection recommendations
- Caching strategy optimization
- Token budget tuning
- Retry limit configuration
- Timeout configuration

### 7. Deployment Requirements

**7.1 Container Configuration**
- Multi-stage Dockerfile for production
- Docker Compose with all services (agent, Redis, PostgreSQL)
- Health checks for all containers
- Resource limits (CPU, memory)
- Restart policies

**7.2 Environment Configuration**
- Separate configs for dev/staging/prod
- Secrets management via env_file
- Feature flags for gradual rollout
- Logging configuration
- Monitoring configuration

**7.3 Production Readiness**
- Comprehensive health check endpoint
- Graceful shutdown handling
- Connection pooling for databases
- Circuit breakers for external services
- Structured JSON logging

### Success Criteria

**Functional Requirements:**
- ✅ StateGraph workflow produces identical output to existing implementation
- ✅ Validation retry loop works correctly (max 3 retries)
- ✅ ReAct agent autonomously selects correct tool sequence
- ✅ Streaming responses work without memory leaks
- ✅ Cache hit rate >30% on test dataset
- ✅ Multi-model support with automatic fallback

**Quality Requirements:**
- ✅ Test coverage >90% for agent service
- ✅ All property tests pass with 100 iterations
- ✅ Load test handles 50 concurrent requests
- ✅ Security tests pass (no prompt injection vulnerabilities)
- ✅ LangSmith evaluation score >90% on test dataset

**Performance Requirements:**
- ✅ P95 latency <5 seconds for cached requests
- ✅ P95 latency <30 seconds for uncached requests
- ✅ Cache hit rate >30% in production
- ✅ Token usage within budget (no overruns)
- ✅ Cost per request <$0.10

**Documentation Requirements:**
- ✅ Complete architecture documentation with diagrams
- ✅ OpenAPI specification for all endpoints
- ✅ Deployment guide with step-by-step instructions
- ✅ Troubleshooting guide with common issues
- ✅ Performance tuning guide with recommendations

**Deployment Requirements:**
- ✅ All services run in Docker containers
- ✅ Health checks pass for all services
- ✅ Graceful shutdown works correctly
- ✅ Logs are structured JSON
- ✅ Monitoring dashboard shows key metrics

### Incremental Implementation Path

**Week 1: Phase 1 Foundation**
- Day 1-2: Convert to StateGraph (Mini-Project 3.1)
- Day 3-4: Add validation retry loop (Mini-Project 3.2)
- Day 5-7: Add checkpointing and testing

**Week 2: Phase 2 Agent**
- Day 1-3: Build ReAct agent with tools (Mini-Project 3.3)
- Day 4-5: Test agent tool selection
- Day 6-7: Optimize agent prompts

**Week 3: Production Features**
- Day 1-2: Add streaming responses (Mini-Project 4.1)
- Day 3-4: Add Redis caching (Mini-Project 4.2)
- Day 5-7: Add multi-model support

**Week 4: Observability & Testing**
- Day 1-2: LangSmith evaluation (Mini-Project 4.3)
- Day 3-4: Cost optimization (Mini-Project 4.4)
- Day 5-7: Comprehensive testing

**Week 5: Documentation & Deployment**
- Day 1-3: Write all documentation
- Day 4-5: Production deployment setup
- Day 6-7: Final testing and polish

### Deliverables

1. **Source Code**: Complete implementation in `agent/` directory
2. **Tests**: All test suites (unit, integration, property, load, security)
3. **Documentation**: All required documentation in `agent/docs/`
4. **Deployment**: Docker Compose configuration with all services
5. **Monitoring**: LangSmith project with evaluation dataset
6. **Demo**: Video walkthrough of key features

### Evaluation Rubric

| Category | Weight | Criteria |
|----------|--------|----------|
| Architecture | 20% | StateGraph design, ReAct agent implementation, tool abstraction |
| Functionality | 25% | All features work correctly, validation loop, streaming, caching |
| Testing | 20% | Test coverage, property tests, load tests, security tests |
| Observability | 15% | LangSmith integration, evaluation pipeline, monitoring |
| Documentation | 10% | Architecture docs, API docs, deployment guide, troubleshooting |
| Production Readiness | 10% | Health checks, error handling, logging, graceful shutdown |

**Total**: 100%

**Passing Grade**: 80% (demonstrates production-ready autonomous agent)

## Correctness Properties

### Property 1: Learning Path Completeness
**Universal Quantification:**
```
∀ concept ∈ LangChainConcepts ∪ LangGraphConcepts:
  ∃ module ∈ Curriculum:
    concept ∈ module.covered_concepts ∧
    (concept ∈ Codebase.patterns ∨ concept ∈ ExternalResources)
```

**Meaning:** Every LangChain and LangGraph concept is covered by at least one module, and is either demonstrated in the existing codebase or provided through external resources.

### Property 2: Progressive Complexity
**Universal Quantification:**
```
∀ module_i, module_j ∈ Curriculum:
  i < j ⟹ complexity(module_i) ≤ complexity(module_j) ∧
  prerequisites(module_j) ⊆ concepts_covered(module_1..i)
```

**Meaning:** Modules are ordered by increasing complexity, and each module's prerequisites are covered by previous modules.

### Property 3: Practical Application
**Universal Quantification:**
```
∀ concept ∈ Curriculum.concepts:
  ∃ exercise ∈ Curriculum.exercises:
    exercise.applies(concept) ∧
    exercise.uses(Codebase) ∧
    exercise.is_executable
```

**Meaning:** Every concept has at least one practical exercise that applies the concept using the existing codebase and can be executed.

### Property 4: Codebase Mapping Accuracy
**Universal Quantification:**
```
∀ pattern ∈ Codebase.langchain_patterns:
  ∃ module ∈ Curriculum:
    pattern ∈ module.mapped_patterns ∧
    module.references(pattern.file_path) ∧
    module.explains(pattern.purpose)
```

**Meaning:** Every LangChain pattern in the codebase is mapped to a curriculum module with accurate file references and explanations.

### Property 5: Exercise Validity
**Universal Quantification:**
```
∀ exercise ∈ Curriculum.exercises:
  exercise.has_clear_objective ∧
  exercise.has_success_criteria ∧
  exercise.has_starter_code ∧
  exercise.has_solution_reference
```

**Meaning:** Every exercise has clear objectives, success criteria, starter code, and solution references.

## Error Handling

### Error Scenario 1: Missing Codebase Files

**Condition:** Referenced codebase files don't exist or have moved
**Response:** Curriculum includes file path validation script
**Recovery:** Update file references in curriculum document

### Error Scenario 2: Outdated LangChain Patterns

**Condition:** Codebase uses deprecated LangChain APIs
**Response:** Curriculum notes deprecated patterns and provides migration guide
**Recovery:** Include both old and new patterns with migration path

### Error Scenario 3: Exercise Execution Failures

**Condition:** Exercises fail due to environment issues
**Response:** Provide Docker-based exercise environment
**Recovery:** Include troubleshooting guide and environment setup script

### Error Scenario 4: Knowledge Gap Identification

**Condition:** Learner identifies missing concepts
**Response:** Curriculum includes feedback mechanism
**Recovery:** Maintain living document with community contributions

## Testing Strategy

### Unit Testing Approach

**Test Coverage:**
- Validate all file references in curriculum exist
- Verify all code examples are syntactically correct
- Check all external resource links are accessible
- Validate exercise starter code runs without errors

**Test Implementation:**
```python
def test_codebase_references_exist():
    """Verify all referenced codebase files exist."""
    for module in curriculum.modules:
        for file_ref in module.file_references:
            assert Path(file_ref).exists()

def test_code_examples_valid():
    """Verify all code examples are syntactically valid."""
    for module in curriculum.modules:
        for example in module.code_examples:
            compile(example.code, '<string>', 'exec')

def test_external_links_accessible():
    """Verify all external resource links are accessible."""
    for module in curriculum.modules:
        for resource in module.external_resources:
            response = requests.head(resource.url)
            assert response.status_code == 200
```

### Property-Based Testing Approach

**Property Test Library:** Hypothesis

**Properties to Test:**
1. All modules have unique identifiers
2. Module dependencies form a DAG (no cycles)
3. Exercise difficulty increases within modules
4. All concepts have at least one exercise
5. All exercises reference existing codebase patterns

**Test Implementation:**
```python
from hypothesis import given, strategies as st

@given(st.lists(st.text(), min_size=1))
def test_module_identifiers_unique(module_ids):
    """Property: All module identifiers are unique."""
    assert len(module_ids) == len(set(module_ids))

def test_module_dependencies_acyclic():
    """Property: Module dependencies form a DAG."""
    graph = build_dependency_graph(curriculum.modules)
    assert is_acyclic(graph)

@given(st.integers(min_value=0, max_value=10))
def test_exercise_difficulty_progression(module_index):
    """Property: Exercise difficulty increases within modules."""
    if module_index < len(curriculum.modules):
        module = curriculum.modules[module_index]
        difficulties = [ex.difficulty for ex in module.exercises]
        assert difficulties == sorted(difficulties)
```

### Integration Testing Approach

**Test Scenarios:**
1. Complete Module 1 exercises using existing codebase
2. Execute all code examples in sequence
3. Follow learning path from start to capstone
4. Verify capstone project requirements are achievable

**Test Implementation:**
```bash
# Integration test script
#!/bin/bash

# Test Module 1 exercises
cd agent
docker-compose up -d
docker-compose exec agent pytest tests/curriculum/module1/

# Test Module 2 exercises
docker-compose exec agent pytest tests/curriculum/module2/

# Test Module 3 exercises (LangGraph)
docker-compose exec agent pytest tests/curriculum/module3/

# Test Module 4 exercises
docker-compose exec agent pytest tests/curriculum/module4/

# Test capstone project
docker-compose exec agent pytest tests/curriculum/capstone/
```

## Performance Considerations

**Learning Time Estimates:**
- Module 1: 20-25 hours (2 weeks, 10-12 hours/week)
- Module 2: 20-25 hours (2 weeks, 10-12 hours/week)
- Module 3: 20-25 hours (2 weeks, 10-12 hours/week)
- Module 4: 20-25 hours (2 weeks, 10-12 hours/week)
- Capstone: 30-40 hours (2-3 weeks)

**Total Time:** 110-140 hours (8-10 weeks at 12-15 hours/week)

**Optimization Strategies:**
- Provide pre-configured Docker environment for exercises
- Include solution code for quick reference
- Offer video walkthroughs for complex concepts
- Create interactive Jupyter notebooks for experimentation

## Security Considerations

**Curriculum Security:**
- All exercises run in isolated Docker containers
- No exercises require production API keys
- Use mock LLM responses for testing
- Sanitize all user inputs in exercises
- Include security best practices module

**LLM Security Topics:**
- Prompt injection prevention
- Output validation and sanitization
- Rate limiting and abuse prevention
- API key management
- Cost control and budget limits

## Dependencies

**Existing Dependencies (from requirements.txt):**
- langchain==1.0.0
- langchain-openai>=1.2.1,<2.0.0
- pydantic==2.12.5
- tenacity==8.2.3
- langsmith==0.1.0

**New Dependencies for Curriculum:**
- langgraph>=0.2.0 (for Module 3 - StateGraph and agents)
- redis>=5.0.0 (for Module 4 - caching exercises)
- psycopg2-binary>=2.9.0 (for Module 3 - PostgreSQL checkpointing)
- jupyter>=1.0.0 (for interactive notebooks)
- pytest-asyncio>=0.21.0 (for async test exercises)
- hypothesis>=6.98.3 (already included, for property tests)
- fastapi[all]>=0.129.0 (for SSE streaming)
- aioredis>=2.0.0 (for async Redis operations)

**External Resources:**
- LangChain documentation (https://python.langchain.com/)
- LangGraph documentation (https://langchain-ai.github.io/langgraph/)
- LangSmith platform (https://smith.langchain.com/)
- OpenRouter API documentation (https://openrouter.ai/docs)
- FastAPI documentation (https://fastapi.tiangolo.com/)

## Implementation Roadmap

### Phase 1: Curriculum Document Creation (Week 1)
- Create detailed module outlines with autonomous agent focus
- Write learning objectives mapped to roadmap phases
- Map codebase patterns to LangChain/LangGraph concepts
- Identify external resource requirements
- Design mini-projects as incremental roadmap implementations

### Phase 2: Mini-Project Development (Weeks 2-4)
- Create starter code for all 10 mini-projects
- Write solution code with detailed explanations
- Develop automated tests for mini-projects
- Create Docker environment for exercises
- Document mini-project dependencies and prerequisites

### Phase 3: Exercise Development (Weeks 5-6)
- Create starter code for all module exercises
- Write solution code with explanations
- Develop automated tests for exercises
- Integrate exercises with mini-projects
- Create progression path from exercises to mini-projects

### Phase 4: Resource Compilation (Week 7)
- Curate external learning resources (LangChain, LangGraph docs)
- Create video walkthroughs for complex topics (StateGraph, ReAct agents)
- Develop interactive Jupyter notebooks for experimentation
- Write troubleshooting guides for common issues
- Create cheat sheets for quick reference

### Phase 5: Capstone Project Scaffolding (Week 8)
- Create capstone project starter template
- Write detailed implementation guide with milestones
- Develop evaluation rubric and success criteria
- Create reference implementation
- Document incremental implementation path

### Phase 6: Testing and Validation (Week 9)
- Execute all mini-projects end-to-end
- Execute all exercises end-to-end
- Validate all code examples
- Test external resource links
- Gather feedback from pilot learners

### Phase 7: Documentation and Deployment (Week 10)
- Write comprehensive README with setup instructions
- Create learning path visualization (Mermaid diagrams)
- Deploy curriculum to learning platform
- Set up feedback collection system
- Create community contribution guidelines

## Change Log

### Version 2.0.0 (2024-01-XX) - Production-Grade Autonomous Agent Focus
- **BREAKING**: Reframed Module 3 as "Autonomous Agent Foundations" with roadmap alignment
- **ADDED**: Phase 1-5 roadmap mapping throughout curriculum
- **ADDED**: 10 mini-projects as incremental roadmap implementations
- **ADDED**: StateGraph patterns for challenge generation workflow (Phase 1)
- **ADDED**: ReAct agent with tool selection patterns (Phase 2)
- **ADDED**: Supervisor pattern for multi-agent orchestration (Phase 4 preview)
- **ADDED**: Conversation memory patterns (Phase 5 preview)
- **ADDED**: Production patterns in Module 4: SSE streaming, Redis caching, LangSmith evaluation
- **ADDED**: Checkpointing with PostgreSQL for production persistence
- **ADDED**: Cost optimization with token budgets and monitoring
- **ADDED**: Security patterns (input validation, prompt injection prevention)
- **ENHANCED**: Capstone project now implements Phase 1-2 with production deployment
- **ENHANCED**: All mini-projects map to specific roadmap phases
- **ENHANCED**: Incremental implementation path (5 weeks) for capstone
- **ENHANCED**: Comprehensive evaluation rubric with production readiness criteria

### Version 1.0.0 (2024-01-XX)
- Initial design document created
- Defined 4-module curriculum structure
- Mapped existing codebase to LangChain concepts
- Identified LangGraph learning requirements
- Created capstone project specification

---

**Document Status:** Updated - Production-Grade Autonomous Agent Focus  
**Version:** 2.0.0  
**Last Updated:** 2024-01-XX  
**Next Review:** After Phase 2 (Mini-Project Development) completion

**Key Changes in v2.0.0:**
- Aligned curriculum with Phase 1-5 autonomous agent roadmap
- Added 10 mini-projects as incremental implementations
- Enhanced Module 3 with StateGraph, ReAct agents, and supervisor patterns
- Enhanced Module 4 with production patterns (streaming, caching, monitoring)
- Redesigned capstone as Phase 1-2 production implementation
- Added comprehensive evaluation rubric and incremental implementation path
