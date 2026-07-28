from uuid import UUID

from fastapi import APIRouter, Depends, File, Form, UploadFile
from sqlalchemy.orm import Session

from app.ai.graph import create_graph
from app.ai.shared.tracing import observe_session, observe_step
from app.database.session import get_db
from app.dependencies import get_current_user
from app.models.user import User
from app.schemas.chat import ChatResponse
from app.services.conversation_service import ConversationService
from app.services.upload_utils import resolve_upload_dir, safe_upload_name

router = APIRouter(
    prefix="/chat",
    tags=["Chat"],
)


def _save_attachment(file: UploadFile) -> dict | None:
    file_bytes = file.file.read()
    if not file_bytes:
        return None

    upload_dir = resolve_upload_dir()
    upload_dir.mkdir(parents=True, exist_ok=True)

    safe_name = safe_upload_name(file.filename or "manual.pdf")
    destination = upload_dir / safe_name
    destination.write_bytes(file_bytes)

    return {
        "filename": file.filename or safe_name,
        "file_path": str(destination.resolve()),
        "file_size": len(file_bytes),
    }


@router.post("", response_model=ChatResponse)
def chat(
    message: str = Form(...),
    conversation_id: UUID | None = Form(None),
    file: UploadFile | None = File(None),
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user),
):
    conversation_service = ConversationService(db)
    conversation = conversation_service.get_or_create(
        conversation_id, current_user.id, message
    )
    history = conversation_service.get_recent_history(conversation)

    attachment = _save_attachment(file) if file is not None else None

    graph = create_graph(db)
    observation_context = observe_step(
        "homeops-chat",
        as_type="chain",
        metadata={
            "user_id": str(current_user.id),
            "conversation_id": str(conversation.id),
            "route": "/chat",
            "message_length": len(message or ""),
            "has_attachment": bool(attachment),
        },
        input_data={"message": message},
    )

    with (
        observation_context as observation,
        observe_session(session_id=str(conversation.id), user_id=str(current_user.id)),
    ):
        try:
            history_messages = [
                {"role": history_message.role, "content": history_message.content} for history_message in history
            ]

            result = graph.invoke(
                {
                    "messages": history_messages
                    + [
                        {
                            "role": "user",
                            "content": message,
                        }
                    ],
                    "user_id": current_user.id,
                    "intent": None,
                    "selected_agents": [],
                    "lookup": None,
                    "appliances": [],
                    "attachment": attachment,
                    "created_home": None,
                    "created_room": None,
                    "created_appliance": None,
                    "updated_appliance": None,
                    "created_manual": None,
                    "manual_source": None,
                    "asset_creation_error": None,
                    "response": None,
                }
            )
            if observation is not None:
                observation.update(
                    output={
                        "response": result["response"],
                        "response_length": len(result.get("response", "") or ""),
                    },
                    metadata={
                        "user_id": str(current_user.id),
                        "route": "/chat",
                    },
                )

            conversation_service.append_turn(conversation, message, result["response"])

            return ChatResponse(
                response=result["response"],
                conversation_id=conversation.id,
            )
        except Exception as exc:
            if observation is not None:
                observation.update(
                    output={"error": str(exc)},
                    level="ERROR",
                    status_message=str(exc),
                )
            raise
