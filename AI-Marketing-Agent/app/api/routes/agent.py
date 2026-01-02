from fastapi import APIRouter, Depends, HTTPException, WebSocket, WebSocketDisconnect
from sqlalchemy.orm import Session
from app.agent.core import get_agent, clear_agent
from app.core.security import get_current_user
from app.db.database import get_db
from app.models.user import User
from pydantic import BaseModel
from typing import List, Dict, Any, Optional
from loguru import logger
import json

router = APIRouter(prefix="/api/agent", tags=["ai-agent"])


class ChatMessage(BaseModel):
    """Chat message schema."""
    message: str
    conversation_id: Optional[str] = None


class ChatResponse(BaseModel):
    """Chat response schema."""
    success: bool
    response: str
    conversation_id: Optional[str] = None
    intermediate_steps: List = []


@router.post("/chat", response_model=ChatResponse)
async def chat_with_agent(
    message: ChatMessage,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db)
):
    """
    Chat with the AI marketing agent.
    
    The agent can:
    - Create and manage contacts
    - Send emails and SMS
    - Create marketing campaigns
    - Generate content
    - Analyze performance
    - Schedule appointments
    """
    try:
        # Get or create agent for user
        agent = get_agent(current_user.id, message.conversation_id)
        
        # Process message
        result = await agent.process_message(message.message)
        
        return ChatResponse(
            success=result["success"],
            response=result["response"],
            conversation_id=result.get("conversation_id"),
            intermediate_steps=result.get("intermediate_steps", [])
        )
        
    except Exception as e:
        logger.error(f"Error in chat endpoint: {str(e)}")
        raise HTTPException(status_code=500, detail=str(e))


@router.get("/history")
async def get_conversation_history(
    current_user: User = Depends(get_current_user)
):
    """Get conversation history with the agent."""
    try:
        agent = get_agent(current_user.id)
        history = agent.get_conversation_history()
        
        return {
            "success": True,
            "history": history
        }
        
    except Exception as e:
        logger.error(f"Error getting history: {str(e)}")
        raise HTTPException(status_code=500, detail=str(e))


@router.post("/clear-memory")
async def clear_agent_memory(
    current_user: User = Depends(get_current_user)
):
    """Clear agent's conversation memory."""
    try:
        agent = get_agent(current_user.id)
        agent.clear_memory()
        
        return {
            "success": True,
            "message": "Agent memory cleared"
        }
        
    except Exception as e:
        logger.error(f"Error clearing memory: {str(e)}")
        raise HTTPException(status_code=500, detail=str(e))


@router.post("/optimize")
async def run_autonomous_optimization(
    current_user: User = Depends(get_current_user)
):
    """
    Run autonomous optimization.
    
    The agent will analyze all campaigns and activities,
    then make optimization decisions automatically.
    """
    try:
        agent = get_agent(current_user.id)
        result = await agent.autonomous_optimize()
        
        return result
        
    except Exception as e:
        logger.error(f"Error in autonomous optimization: {str(e)}")
        raise HTTPException(status_code=500, detail=str(e))


@router.websocket("/ws/{user_id}")
async def websocket_chat(websocket: WebSocket, user_id: int):
    """
    WebSocket endpoint for real-time chat with agent.
    """
    await websocket.accept()
    
    try:
        # Get agent for user
        agent = get_agent(user_id)
        
        while True:
            # Receive message
            data = await websocket.receive_text()
            message_data = json.loads(data)
            
            # Process with agent
            result = await agent.process_message(message_data["message"])
            
            # Send response
            await websocket.send_json({
                "type": "agent_response",
                "response": result["response"],
                "success": result["success"]
            })
            
    except WebSocketDisconnect:
        logger.info(f"WebSocket disconnected for user {user_id}")
    except Exception as e:
        logger.error(f"WebSocket error: {str(e)}")
        await websocket.send_json({
            "type": "error",
            "error": str(e)
        })
