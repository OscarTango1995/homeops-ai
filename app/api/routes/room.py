from uuid import UUID

from fastapi import APIRouter, Depends, status
from sqlalchemy.orm import Session

from app.database.session import get_db
from app.dependencies import get_current_user
from app.models.user import User
from app.schemas.room import RoomCreate, RoomResponse, RoomUpdate
from app.services.room_service import RoomService

homes_router = APIRouter(prefix="/homes/{home_id}/rooms", tags=["Rooms"])
rooms_router = APIRouter(prefix="/rooms", tags=["Rooms"])


@homes_router.post("", response_model=RoomResponse, status_code=status.HTTP_201_CREATED)
def create_room(
    home_id: UUID,
    room_data: RoomCreate,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user),
) -> RoomResponse:
    return RoomService(db).create(room_data, home_id, current_user.id)


@homes_router.get("", response_model=list[RoomResponse])
def list_rooms(
    home_id: UUID,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user),
) -> list[RoomResponse]:
    return RoomService(db).get_all(home_id, current_user.id)


@rooms_router.get("/{room_id}", response_model=RoomResponse)
def get_room(
    room_id: UUID,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user),
) -> RoomResponse:
    return RoomService(db).get_by_id(room_id, current_user.id)


@rooms_router.patch("/{room_id}", response_model=RoomResponse)
def update_room(
    room_id: UUID,
    room_data: RoomUpdate,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user),
) -> RoomResponse:
    return RoomService(db).update(room_id, room_data, current_user.id)


@rooms_router.delete("/{room_id}", status_code=status.HTTP_204_NO_CONTENT)
def delete_room(
    room_id: UUID,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user),
) -> None:
    RoomService(db).delete(room_id, current_user.id)
