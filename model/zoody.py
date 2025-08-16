import secrets
from datetime import datetime

from sqlalchemy import Column, String, Boolean, ForeignKey, DateTime
from sqlalchemy.dialects.postgresql import INTEGER, FLOAT
from sqlalchemy.orm import relationship

from database.postgres import Base


class BaseModel:
    id = Column(INTEGER, primary_key=True, autoincrement=True, index=True)
    created_at = Column(DateTime, default=datetime.utcnow)
    updated_at = Column(DateTime, default=datetime.utcnow, onupdate=datetime.utcnow)


class Business(Base, BaseModel):
    __tablename__ = "businesses"

    name = Column(String, nullable=False)
    description = Column(String)
    token = Column(String, unique=True, nullable=False, default=lambda: secrets.token_urlsafe(32))
    subscription = Column(INTEGER, default=0)

    accounts = relationship("Account", back_populates="business")


class Account(Base, BaseModel):
    __tablename__ = "accounts"

    name = Column(String, nullable=False)
    enabled = Column(Boolean, default=True)
    description = Column(String)
    owner = Column(String, nullable=False)
    business_id = Column(INTEGER, ForeignKey("businesses.id"))

    business = relationship("Business", back_populates="accounts")
    documents = relationship("Document", back_populates="account")
    messages = relationship("Message", back_populates="account")


class Document(Base, BaseModel):
    __tablename__ = "documents"

    name = Column(String, nullable=False)
    content = Column(String, nullable=False)
    account_id = Column(INTEGER, ForeignKey("accounts.id"))

    account = relationship("Account", back_populates="documents")


class Message(Base, BaseModel):
    __tablename__ = "messages"

    account_id = Column(INTEGER, ForeignKey("accounts.id"))
    question = Column(String, nullable=False)
    answer = Column(String)
    related_documents_id = Column(INTEGER, ForeignKey("documents.id"))
    answered = Column(Boolean, default=False)
    checked = Column(Boolean, default=False)
    sender = Column(String)
    completion_cost = Column(FLOAT, default=0)
    embedding_cost = Column(FLOAT, default=0)

    account = relationship("Account", back_populates="messages")
    related_document = relationship("Document")
