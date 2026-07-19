from fastapi import APIRouter, Depends
from sqlalchemy.orm import Session

from app.ai.graph import create_graph
from app.database.session import get_db
from app.dependencies import get_current_user
from app.models.user import User
from app.schemas.chat import ChatRequest, ChatResponse

router = APIRouter(
    prefix="/chat",
    tags=["Chat"],
)


@router.post("", response_model=ChatResponse)
def chat(
    request: ChatRequest,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user),
):
    graph = create_graph(db)

    result = graph.invoke(
        {
            "messages": [
                {
                    "role": "user",
                    "content": request.message,
                }
            ],
            "user_id": current_user.id,
            "intent": None,
            "selected_agents": [],
            "lookup": None,
            "appliances": [],
            "response": None,
        }
    )

    return ChatResponse(
        response=result["response"],
    )