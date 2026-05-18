from typing import Annotated, Optional, TypedDict, List
from langchain_core.messages import BaseMessage
from langgraph.graph.message import add_messages

class ChallengeAgentState(TypedDict):
    """
    State for the CTF Challenge Generator agent.
    
    Attributes:
        messages: List of chat messages in the conversation.
        phase: Current phase of the graph ("generating", "assistance").
        specs: Extracted specifications for the challenge.
        challenge_id: ID of the created challenge in CTFd.
        challenge_name: Name of the challenge.
        files: Dictionary containing paths to generated files.
        error: Error message if any operation failed.
    """
    messages: Annotated[List[BaseMessage], add_messages]
    phase: str  # "generating" | "assistance"
    specs: Optional[dict]
    challenge_id: Optional[int]
    challenge_name: Optional[str]
    files: Optional[dict]
    docker_compose: Optional[str]
    dockerfile: Optional[str]
    entrypoint: Optional[str]
    api_logs: Optional[List[dict]]
    error: Optional[str]
