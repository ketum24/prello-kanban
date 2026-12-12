from sqlalchemy import ForeignKey, String, DateTime
from sqlalchemy.orm import DeclarativeBase, Mapped, mapped_column, relationship
from typing import List, Optional
from datetime import datetime, timezone

class Base(DeclarativeBase):
    pass


class User(Base):
    __tablename__ = "user_account"
    id: Mapped[int] = mapped_column(primary_key=True)
    username: Mapped[str] = mapped_column(String(30))
    email: Mapped[str] = mapped_column()
    hashed_password: Mapped[str] = mapped_column()
    created_at: Mapped[datetime] = mapped_column(DateTime, default=lambda: datetime.now(timezone.utc))
    memberships : Mapped[List["Member"]] = relationship(back_populates="user")

class Group(Base):
    __tablename__ = "group_info"
    id: Mapped[int] = mapped_column(primary_key=True)
    name: Mapped[str] = mapped_column(String(30))
    description: Mapped[str] = mapped_column(String(250))
    members: Mapped[List["Member"]] = relationship(back_populates="group", cascade="all, delete-orphan")
    boards: Mapped[List["Board"]] = relationship(back_populates="group")
    created_by_id: Mapped[int] = mapped_column(ForeignKey("user_account.id"))
    created_at: Mapped[datetime] = mapped_column(DateTime, default=lambda: datetime.now(timezone.utc))


class GroupInvite(Base):
    __tablename__ = "group_invite"
    id: Mapped[int] = mapped_column(primary_key=True)
    group_id: Mapped[int] = mapped_column(ForeignKey("group_info.id"))
    code: Mapped[str] = mapped_column(unique=True) # random url code
    created_by: Mapped[int] = mapped_column(ForeignKey("user_account.id"))
    max_uses: Mapped[int] = mapped_column(nullable=True) # max uses, null means infinite
    use_count: Mapped[int] = mapped_column(nullable=True, default=0, server_default="0")
    expires_at: Mapped[datetime] = mapped_column(DateTime, nullable=True) # null means no time limit
    granted_role: Mapped[str] = mapped_column(String(30), default="viewer")
    # is_active: Mapped[bool] = mapped_column(default=True)



class Member(Base):
    __tablename__ = "member_list"
    group_id: Mapped[int] = mapped_column(ForeignKey("group_info.id", ondelete="CASCADE"), primary_key=True)
    user_id: Mapped[int] = mapped_column(ForeignKey("user_account.id"), primary_key=True)
    role: Mapped[str] = mapped_column(String(30))
    joined_at: Mapped[datetime] = mapped_column(DateTime, default=lambda: datetime.now(timezone.utc))
    user: Mapped["User"] = relationship(back_populates="memberships")
    group: Mapped["Group"] = relationship(back_populates="members")




class Board(Base):
    __tablename__ = "board_info"
    id: Mapped[int] = mapped_column(primary_key=True)
    group_id: Mapped[int] = mapped_column(ForeignKey("group_info.id"))
    title: Mapped[str] = mapped_column(String(50))
    created_at: Mapped[datetime] = mapped_column(DateTime, default=lambda: datetime.now(timezone.utc))
    group: Mapped["Group"] = relationship(back_populates="boards")
    lists: Mapped[List["List"]] = relationship(back_populates="board", order_by="List.position")


class List(Base):
    __tablename__ = "list_info"
    id: Mapped[int] = mapped_column(primary_key=True)
    board_id: Mapped[int] = mapped_column(ForeignKey("board_info.id"))
    title: Mapped[str] = mapped_column(String(30))
    position: Mapped[int] = mapped_column()
    created_at: Mapped[datetime] = mapped_column(DateTime, default=lambda: datetime.now(timezone.utc))
    board: Mapped["Board"] = relationship(back_populates="lists")
    tasks: Mapped[List["Task"]] = relationship(back_populates="list", order_by="Task.position")


class Task(Base):
    __tablename__ = "task_info"
    id: Mapped[int] = mapped_column(primary_key=True)
    title: Mapped[str] = mapped_column(String(50))
    description: Mapped[str] = mapped_column(String(250))
    list_id: Mapped[int] = mapped_column(ForeignKey("list_info.id"))
    position: Mapped[int] = mapped_column()
    assigned_to_id: Mapped[Optional[int]] = mapped_column(ForeignKey("user_account.id"))
    created_by: Mapped[int] = mapped_column(ForeignKey("user_account.id"))
    due_date: Mapped[Optional[datetime]] = mapped_column(DateTime, default=None, nullable=True)
    completed_at: Mapped[Optional[datetime]] = mapped_column(DateTime, default=None, nullable=True)
    list: Mapped["List"] = relationship(back_populates="tasks")
