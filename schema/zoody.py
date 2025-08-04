# schemas.py
from pydantic import BaseModel
from uuid import UUID
from typing import Optional
from datetime import datetime

# Base schema for Account
class AccountBase(BaseModel):
    name: str
    enabled: bool = True
    description: Optional[str] = None
    owner: str
    business_id: UUID

# Schema for creating an account
class AccountCreate(AccountBase):
    pass

# Schema for updating an account
class AccountUpdate(AccountBase):
    name: Optional[str] = None
    enabled: Optional[bool] = None
    description: Optional[str] = None

# Schema for account output (when fetching data)
class AccountOut(AccountBase):
    id: UUID
    created_at: datetime
    updated_at: datetime

    class Config:
        orm_mode = True  # Allows Pydantic to work with SQLAlchemy models


# Base schema for Business
class BusinessBase(BaseModel):
    name: str
    description: Optional[str] = None

# Schema for creating a business
class BusinessCreate(BusinessBase):
    token: str  # Token for the business

# Schema for updating a business
class BusinessUpdate(BusinessBase):
    name: Optional[str] = None
    description: Optional[str] = None

# Schema for business output (when fetching data)
class BusinessOut(BusinessBase):
    id: UUID
    token: str
    created_at: datetime
    updated_at: datetime

    class Config:
        orm_mode = True


# Base schema for Document
class DocumentBase(BaseModel):
    name: str
    content: str
    account_id: UUID

# Schema for creating a document
class DocumentCreate(DocumentBase):
    pass

# Schema for updating a document
class DocumentUpdate(DocumentBase):
    name: Optional[str] = None
    content: Optional[str] = None

# Schema for document output (when fetching data)
class DocumentOut(DocumentBase):
    id: UUID
    created_at: datetime
    updated_at: datetime

    class Config:
        orm_mode = True


# Base schema for Message
class MessageBase(BaseModel):
    account_id: UUID
    question: str
    answer: Optional[str] = None
    related_documents_id: Optional[UUID] = None
    answered: bool = False
    checked: bool = False
    sender: str

# Schema for creating a message
class MessageCreate(MessageBase):
    pass

# Schema for updating a message
class MessageUpdate(MessageBase):
    question: Optional[str] = None
    answer: Optional[str] = None
    answered: Optional[bool] = None
    checked: Optional[bool] = None

# Schema for message output (when fetching data)
class MessageOut(MessageBase):
    id: UUID
    created_at: datetime
    updated_at: datetime

    class Config:
        orm_mode = True
