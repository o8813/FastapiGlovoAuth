from sqlalchemy import String, Date, Enum, ForeignKey
from sqlalchemy.orm import mapped_column, Mapped, relationship
from .connection import Base
from typing import Optional
from enum import Enum as PyEnum
from datetime import date

class StatusChoices(str, PyEnum):
    USER = 'User'
    OWNER = 'Owner'
    COURIER = 'Courier'

class User(Base):
    __tablename__ = 'user'

    id: Mapped[int] = mapped_column(autoincrement=True, primary_key=True)
    username: Mapped[str] = mapped_column(String(30), unique=True)
    email: Mapped[Optional[str]] = mapped_column(unique=True)
    phone: Mapped[Optional[str]] = mapped_column(unique=True)
    password: Mapped[str] = mapped_column()
    status: Mapped[StatusChoices] = mapped_column(Enum(StatusChoices), default='User')
    registered_date: Mapped[date] = mapped_column(Date, default=date.today)

    user_refresh: Mapped['UserRefresh'] = relationship(back_populates='refresh_user',
                                                       cascade='all, delete-orphan')

    def __repr__(self):
        return f'User(id={self.id!r}, username={self.username!r}, status={self.status!r})'

class UserRefresh(Base):
    __tablename__ = 'user_refresh'

    id: Mapped[int] = mapped_column(autoincrement=True, primary_key=True)
    user_id: Mapped[int] = mapped_column(ForeignKey('user.id', ondelete='CASCADE'), nullable=False)
    token: Mapped[str] = mapped_column(unique=True)

    refresh_user: Mapped[User] = relationship(back_populates='user_refresh')

    def __repr__(self):
        return f'UserRefresh(id={self.id!r}, user_id={self.user_id!r})'