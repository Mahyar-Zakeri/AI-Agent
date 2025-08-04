from sqlalchemy import Column, String, Boolean, ForeignKey, DateTime
from sqlalchemy.orm import relationship
from sqlalchemy.dialects.postgresql import UUID
from datetime import datetime
import uuid
from database import Base

# Base model for shared fields
class BaseModel:
    id = Column(UUID(as_uuid=True), primary_key=True, default=uuid.uuid4, index=True)
    created_at = Column(DateTime, default=datetime.utcnow)
    updated_at = Column(DateTime, default=datetime.utcnow, onupdate=datetime.utcnow)

# Business model
class Business(Base, BaseModel):
    __tablename__ = "businesses"

    name = Column(String, nullable=False)
    description = Column(String)
    token = Column(String, unique=True, nullable=False)

    accounts = relationship("Account", back_populates="business")

# Account model
class Account(Base, BaseModel):
    __tablename__ = "accounts"

    name = Column(String, nullable=False)
    enabled = Column(Boolean, default=True)
    description = Column(String)
    owner = Column(String, nullable=False)
    business_id = Column(UUID(as_uuid=True), ForeignKey("businesses.id"))

    business = relationship("Business", back_populates="accounts")
    documents = relationship("Document", back_populates="account")
    messages = relationship("Message", back_populates="account")

# Document model
class Document(Base, BaseModel):
    __tablename__ = "documents"

    name = Column(String, nullable=False)
    content = Column(String, nullable=False)
    account_id = Column(UUID(as_uuid=True), ForeignKey("accounts.id"))

    account = relationship("Account", back_populates="documents")

# Message model
class Message(Base, BaseModel):
    __tablename__ = "messages"

    account_id = Column(UUID(as_uuid=True), ForeignKey("accounts.id"))
    question = Column(String, nullable=False)
    answer = Column(String)
    related_documents_id = Column(UUID(as_uuid=True), ForeignKey("documents.id"))
    answered = Column(Boolean, default=False)
    checked = Column(Boolean, default=False)
    sender = Column(String)

    account = relationship("Account", back_populates="messages")
    related_document = relationship("Document")
