from fastapi import APIRouter, HTTPException
from fastapi.responses import JSONResponse
from schema import ChatRequest, ChatResponse
from agents.orchestrator import ProjectManager


chat_router = APIRouter(
    prefix="/chat", 
    tags=["Chat-bot"]
)


@chat_router.post("/", response_model=ChatResponse)
async def chat(request: ChatRequest):
    try:
        user_id = request.user_id
        print(f"Received request from user ID: {user_id}")  # Debug log
        if not user_id:
            raise HTTPException(status_code=400, detail="User ID is required")
        agent = ProjectManager()

        print(f"Processing question: {request.message}")  # Debug log
        print(f"Thread ID: {request.thread_id}")  # Debug log
                
        return ChatResponse(

            response=await agent.ainvoke(
                question=request.message,
                thread_id=request.thread_id,
                user_id=user_id
            )
        )

    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Error processing request: {str(e)}")