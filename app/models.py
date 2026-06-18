from sqlalchemy import ForeignKey, String
from sqlalchemy.orm import DeclarativeBase, Mapped, mapped_column, relationship
from typing import List

class Base(DeclarativeBase):
    pass


class User(Base):
    __tablename__ = "user_account"
    id: Mapped[int] = mapped_column(primary_key=True)
    username: Mapped[str] = mapped_column(String(30))
    email: Mapped[str] = mapped_column()
    hashed_password: Mapped[str] = mapped_column() 
    created_at: Mapped[str] = mapped_column()
    membership : Mapped[List["Members"]] = relationship(
        back_populates="user", 
        cascade="all, delete-orphan"
        )

class Groups():
    __tablename__ = "group_info"
    id: Mapped[int] = mapped_column(primary_key=True)
    name: Mapped[str] = mapped_column(String(30))
    description: Mapped[str] = mapped_column(String(250))
    created_by: Mapped[str] = mapped_column(String(30))
    created_at: Mapped[str] = mapped_column()


class Members():
    __tablename__ = "member_list"
    group_id: Mapped[int] = mapped_column(ForeignKey("group_info.id"))
    user_id: Mapped[int] = mapped_column(ForeignKey("user_account.id"))
    user: Mapped["User"] = relationship(back_populates="membership")
    role: Mapped[str] = mapped_column(String(30))
    joined_at: Mapped[str] = mapped_column()



class Boards():
    __tablename__ = "board_info"
    id: Mapped[int] = mapped_column(primary_key=True)
    group_id: Mapped[int] = mapped_column(ForeignKey("group_info.id"))
    title: Mapped[str] = mapped_column(String(50))
    created_at: Mapped[str] = mapped_column()


class Lists():
    __tablename__ = "list_info"
    id: Mapped[int] = mapped_column(primary_key=True)
    board_id: Mapped[int] = mapped_column(ForeignKey("board_info.id"))
    position: Mapped[int] = mapped_column()
    created_at: Mapped[str] = mapped_column()


class Tasks():
    __tablename__ = "task_info"
    id: Mapped[int] = mapped_column(primary_key=True)
    title: Mapped[str] = mapped_column(String(50))
    description: Mapped[str] = mapped_column(String(250))
    list_id: Mapped[int] = mapped_column(ForeignKey("list_info.id"))
    position: Mapped[int] = mapped_column()
    assigned_to: Mapped[str] = mapped_column(String(30))
    created_by: Mapped[str] = mapped_column(String(30))
    due_date: Mapped[str] = mapped_column()
    completed_at: Mapped[str] = mapped_column()