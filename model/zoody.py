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

    name = Column(String, nullable=False, unique=True)
    description = Column(String)
    token = Column(String, unique=True, nullable=False, default=lambda: secrets.token_urlsafe(32))
    subscription = Column(INTEGER, default=0)
    admin = Column(Boolean, nullable=True, default=False)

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


class MessageDocument(Base):
    __tablename__ = "message_documents"

    message_id = Column(INTEGER, ForeignKey("messages.id"), primary_key=True)
    document_id = Column(INTEGER, ForeignKey("documents.id"), primary_key=True)
    match_score = Column(FLOAT, nullable=False)   # <--- store score here

    # Relationships back
    message = relationship("Message", back_populates="message_documents")
    document = relationship("Document", back_populates="message_documents")


class Document(Base, BaseModel):
    __tablename__ = "documents"

    id = Column(INTEGER, primary_key=True, autoincrement=True)
    name = Column(String, nullable=False)
    content = Column(String, nullable=False)
    account_id = Column(INTEGER, ForeignKey("accounts.id"))

    account = relationship("Account", back_populates="documents")
    message_documents = relationship("MessageDocument", back_populates="document", cascade="all, delete-orphan")

    # convenience: access related messages directly
    messages = relationship("Message", secondary="message_documents", viewonly=True)


class Message(Base, BaseModel):
    __tablename__ = "messages"

    id = Column(INTEGER, primary_key=True, autoincrement=True)
    account_id = Column(INTEGER, ForeignKey("accounts.id"))
    question = Column(String, nullable=False)
    answer = Column(String)
    answered = Column(Boolean, default=False)
    checked = Column(Boolean, default=False)
    sender = Column(String)
    completion_cost = Column(FLOAT, default=0)
    embedding_cost = Column(FLOAT, default=0)
    clean_question = Column(String, nullable=True)

    account = relationship("Account", back_populates="messages")
    message_documents = relationship("MessageDocument", back_populates="message", cascade="all, delete-orphan")

    # convenience: access related documents directly
    related_documents = relationship("Document", secondary="message_documents", viewonly=True)