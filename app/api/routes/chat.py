import httpx
from fastapi import APIRouter, HTTPException
from typing import Any, List
from sqlmodel import select

from app.api.deps import CurrentUser, SessionDep
from app.core.config import settings
from app.models import (
    ChatRequest, 
    ChatResponse, 
    ChatCompletionRequest, 
    ChatCompletionResponse, 
    ChatMessage,
    ChatHistory
)

router = APIRouter(prefix="/chat", tags=["chat"])

@router.get("/history", response_model=List[ChatHistory])
async def get_chat_history(
    current_user: CurrentUser,
    session: SessionDep,
    skip: int = 0,
    limit: int = 50
) -> Any:
    """
    Get chat history for the current user.
    Requires authentication.
    """
    statement = (
        select(ChatHistory)
        .where(ChatHistory.user_id == current_user.id)
        .order_by(ChatHistory.timestamp.desc())
        .offset(skip)
        .limit(limit)
    )
    chat_history = session.exec(statement).all()
    return chat_history

@router.post("/", response_model=ChatResponse)
async def chat_completion(
    chat_request: ChatRequest, 
    current_user: CurrentUser,
    session: SessionDep
) -> Any:
    """
    Get chat completion from Ollama API.
    Requires authentication.
    """
    if not settings.OLLAMA_API_KEY:
        raise HTTPException(
            status_code=500, 
            detail="Ollama API key not configured"
        )
    
    # Prepare the request for Ollama API
    ollama_request = ChatCompletionRequest(
        model="deepseek-r1:1.5b",
        messages=[
            ChatMessage(role="user", content=chat_request.message)
        ]
    )
    
    # Make request to Ollama API
    async with httpx.AsyncClient() as client:
        try:
            response = await client.post(
                f"{settings.OLLAMA_BASE_URL}/api/chat/completions",
                headers={
                    "Authorization": f"Bearer {settings.OLLAMA_API_KEY}",
                    "Content-Type": "application/json"
                },
                json=ollama_request.model_dump(),
                timeout=30.0
            )
            response.raise_for_status()
            
        except httpx.TimeoutException:
            raise HTTPException(
                status_code=504, 
                detail="Request to Ollama API timed out"
            )
        except httpx.HTTPStatusError as e:
            raise HTTPException(
                status_code=e.response.status_code,
                detail=f"Ollama API error: {e.response.text}"
            )
        except Exception as e:
            raise HTTPException(
                status_code=500,
                detail=f"Failed to connect to Ollama API: {str(e)}"
            )
    
    try:
        # Parse the response from Ollama
        ollama_response = ChatCompletionResponse(**response.json())
        
        # Extract the message from the response
        if ollama_response.choices and len(ollama_response.choices) > 0:
            assistant_message = ollama_response.choices[0].message.content
            model_used = ollama_response.model
        else:
            raise HTTPException(
                status_code=500,
                detail="No response received from Ollama API"
            )
        
        # Save chat history
        chat_history = ChatHistory(
            user_id=current_user.id,
            request=chat_request.message,
            response=assistant_message
        )
        session.add(chat_history)
        session.commit()
        
        return ChatResponse(
            message=assistant_message,
            model=model_used
        )
        
    except Exception as e:
        raise HTTPException(
            status_code=500,
            detail=f"Failed to parse Ollama API response: {str(e)}"
        ) 