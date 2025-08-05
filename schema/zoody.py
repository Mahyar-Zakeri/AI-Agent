from datetime import datetime
from typing import Optional
from uuid import UUID

from pydantic import BaseModel


class AccountBase(BaseModel):
    name: str
    enabled: bool = True
    description: Optional[str] = None
    owner: str
    business_id: UUID


class AccountCreate(AccountBase):
    pass


class AccountUpdate(AccountBase):
    name: Optional[str] = None
    enabled: Optional[bool] = None
    description: Optional[str] = None


class AccountOut(AccountBase):
    id: UUID
    created_at: datetime
    updated_at: datetime

    class Config:
        orm_mode = True


class BusinessBase(BaseModel):
    name: str
    description: Optional[str] = None


class BusinessCreate(BusinessBase):
    pass


class BusinessUpdate(BusinessBase):
    name: Optional[str] = None
    description: Optional[str] = None


class BusinessOut(BusinessBase):
    id: UUID
    token: str
    created_at: datetime
    updated_at: datetime

    class Config:
        orm_mode = True


class DocumentBase(BaseModel):
    name: str
    content: str
    account_id: UUID


class DocumentCreate(DocumentBase):
    pass


class DocumentUpdate(DocumentBase):
    name: Optional[str] = None
    content: Optional[str] = None


class DocumentOut(DocumentBase):
    id: UUID
    created_at: datetime
    updated_at: datetime

    class Config:
        orm_mode = True


class MessageBase(BaseModel):
    account_id: UUID
    question: str
    answer: Optional[str] = None
    related_documents_id: Optional[UUID] = None
    answered: bool = False
    checked: bool = False
    sender: str


class MessageCreate(MessageBase):
    pass


class MessageUpdate(MessageBase):
    question: Optional[str] = None
    answer: Optional[str] = None
    answered: Optional[bool] = None
    checked: Optional[bool] = None


class MessageOut(MessageBase):
    id: UUID
    created_at: datetime
    updated_at: datetime

    class Config:
        orm_mode = True
