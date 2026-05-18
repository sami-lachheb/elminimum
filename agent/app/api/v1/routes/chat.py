import logging
from fastapi import APIRouter, HTTPException, Depends
from langchain_core.messages import HumanMessage, AIMessage

from app.models.schemas import ChatRequest, ChatResponse
from app.services.agent_graph import get_graph
from app.core.config import AGENT_CHECKPOINT_DB_PATH
from langgraph.checkpoint.sqlite.aio import AsyncSqliteSaver
import os
from langsmith import traceable

logger = logging.getLogger(__name__)

router = APIRouter()



async def get_checkpointer():
    """Dependency to get or create the checkpointer."""
    # Ensure data directory exists
    os.makedirs(os.path.dirname(AGENT_CHECKPOINT_DB_PATH), exist_ok=True)
    async with AsyncSqliteSaver.from_conn_string(AGENT_CHECKPOINT_DB_PATH) as saver:
        yield saver

@router.post("/chat", response_model=ChatResponse)
@traceable(name="Architect Chat Endpoint")
async def chat(request: ChatRequest):
    """
    Conversational endpoint for CTF challenge generation and assistance.
    """
    logger.info(f"Chat request received for thread_id: {request.thread_id}")
    
    # Ensure data directory exists
    os.makedirs(os.path.dirname(AGENT_CHECKPOINT_DB_PATH), exist_ok=True)
    
    try:
        async with AsyncSqliteSaver.from_conn_string(AGENT_CHECKPOINT_DB_PATH) as saver:
            graph = get_graph(checkpointer=saver)
            
            # Prepare input
            inputs = {
                "messages": [HumanMessage(content=request.message)]
            }
            
            # Config for persistence
            config = {"configurable": {"thread_id": request.thread_id}}
            
            # Run the graph
            # Note: We use ainvoke and wait for it to reach END or interrupt
            final_state = await graph.ainvoke(inputs, config=config)
            
            # Extract response
            last_message = final_state["messages"][-1].content
            phase = final_state.get("phase", "unknown")
            challenge_id = final_state.get("challenge_id")
            error = final_state.get("error")
            
            # Extract challenge_path from files if present
            challenge_path = None
            if final_state.get("files"):
                challenge_path = final_state["files"].get("challenge_path")
            
            return ChatResponse(
                thread_id=request.thread_id,
                response=last_message,
                phase=phase,
                challenge_id=challenge_id,
                challenge_path=challenge_path,
                error=error
            )
            
    except Exception as e:
        logger.error(f"Error in chat endpoint: {str(e)}", exc_info=True)
        raise HTTPException(
            status_code=500,
            detail={
                "error": "chat_error",
                "details": str(e)
            }
        )
@router.get("/chat/{thread_id}/history")
@traceable(name="Get Chat History Endpoint")
async def get_chat_history(thread_id: str):
    """
    Retrieve message history for a specific thread.
    """
    logger.info(f"Fetching history for thread_id: {thread_id}")
    
    if not os.path.exists(AGENT_CHECKPOINT_DB_PATH):
        return {"messages": []}
        
    try:
        async with AsyncSqliteSaver.from_conn_string(AGENT_CHECKPOINT_DB_PATH) as saver:
            graph = get_graph(checkpointer=saver)
            config = {"configurable": {"thread_id": thread_id}}
            
            state = await graph.aget_state(config)
            
            if not state or not state.values:
                return {"messages": []}
            
            messages = state.values.get("messages", [])
            
            formatted_messages = []
            for msg in messages:
                # Identify role based on message type
                role = "assistant" if isinstance(msg, AIMessage) else "user"
                # Skip system messages or other internal types for UI
                if role in ["assistant", "user"]:
                    formatted_messages.append({
                        "role": role,
                        "content": msg.content
                    })
            
            return {"messages": formatted_messages}
            
    except Exception as e:
        logger.error(f"Error fetching chat history: {str(e)}", exc_info=True)
        raise HTTPException(
            status_code=500,
            detail=f"Failed to fetch history: {str(e)}"
        )
