from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session
from uuid import UUID
from typing import List
from crud.zoody import create_account, get_account, get_all_accounts, update_account, delete_account
from crud.zoody import create_business, get_business, get_all_businesses, update_business, delete_business
from crud.zoody import create_document, get_document, get_all_documents, update_document, delete_document
from crud.zoody import create_message, get_message, get_all_messages, update_message, delete_message
from schema.zoody import AccountCreate, AccountUpdate, AccountOut
from schema.zoody import BusinessCreate, BusinessUpdate, BusinessOut
from schema.zoody import DocumentCreate, DocumentUpdate, DocumentOut
from schema.zoody import MessageCreate, MessageUpdate, MessageOut
from database import get_db

# --- Router for Account ---
account_router = APIRouter()

# Create an account
@account_router.post("/", response_model=AccountOut)
def create_new_account(account: AccountCreate, db: Session = Depends(get_db)):
    return create_account(db, account)

# Get account by ID
@account_router.get("/{account_id}", response_model=AccountOut)
def read_account(account_id: UUID, db: Session = Depends(get_db)):
    db_account = get_account(db, account_id)
    if db_account is None:
        raise HTTPException(status_code=404, detail="Account not found")
    return db_account

# Get all accounts
@account_router.get("/", response_model=List[AccountOut])
def read_all_accounts(skip: int = 0, limit: int = 100, db: Session = Depends(get_db)):
    return get_all_accounts(db, skip=skip, limit=limit)

# Update an account
@account_router.put("/{account_id}", response_model=AccountOut)
def update_existing_account(account_id: UUID, account: AccountUpdate, db: Session = Depends(get_db)):
    db_account = update_account(db, account_id, account)
    if db_account is None:
        raise HTTPException(status_code=404, detail="Account not found")
    return db_account

# Delete an account
@account_router.delete("/{account_id}", response_model=AccountOut)
def delete_existing_account(account_id: UUID, db: Session = Depends(get_db)):
    db_account = delete_account(db, account_id)
    if db_account is None:
        raise HTTPException(status_code=404, detail="Account not found")
    return db_account


# --- Router for Business ---
business_router = APIRouter()

# Create a business
@business_router.post("/", response_model=BusinessOut)
def create_new_business(business: BusinessCreate, db: Session = Depends(get_db)):
    return create_business(db, business)

# Get business by ID
@business_router.get("/{business_id}", response_model=BusinessOut)
def read_business(business_id: UUID, db: Session = Depends(get_db)):
    db_business = get_business(db, business_id)
    if db_business is None:
        raise HTTPException(status_code=404, detail="Business not found")
    return db_business

# Get all businesses
@business_router.get("/", response_model=List[BusinessOut])
def read_all_businesses(skip: int = 0, limit: int = 100, db: Session = Depends(get_db)):
    return get_all_businesses(db, skip=skip, limit=limit)

# Update a business
@business_router.put("/{business_id}", response_model=BusinessOut)
def update_existing_business(business_id: UUID, business: BusinessUpdate, db: Session = Depends(get_db)):
    db_business = update_business(db, business_id, business)
    if db_business is None:
        raise HTTPException(status_code=404, detail="Business not found")
    return db_business

# Delete a business
@business_router.delete("/{business_id}", response_model=BusinessOut)
def delete_existing_business(business_id: UUID, db: Session = Depends(get_db)):
    db_business = delete_business(db, business_id)
    if db_business is None:
        raise HTTPException(status_code=404, detail="Business not found")
    return db_business


# --- Router for Document ---
document_router = APIRouter()

# Create a document
@document_router.post("/", response_model=DocumentOut)
def create_new_document(document: DocumentCreate, db: Session = Depends(get_db)):
    return create_document(db, document)

# Get document by ID
@document_router.get("/{document_id}", response_model=DocumentOut)
def read_document(document_id: UUID, db: Session = Depends(get_db)):
    db_document = get_document(db, document_id)
    if db_document is None:
        raise HTTPException(status_code=404, detail="Document not found")
    return db_document

# Get all documents
@document_router.get("/", response_model=List[DocumentOut])
def read_all_documents(skip: int = 0, limit: int = 100, db: Session = Depends(get_db)):
    return get_all_documents(db, skip=skip, limit=limit)

# Update a document
@document_router.put("/{document_id}", response_model=DocumentOut)
def update_existing_document(document_id: UUID, document: DocumentUpdate, db: Session = Depends(get_db)):
    db_document = update_document(db, document_id, document)
    if db_document is None:
        raise HTTPException(status_code=404, detail="Document not found")
    return db_document

# Delete a document
@document_router.delete("/{document_id}", response_model=DocumentOut)
def delete_existing_document(document_id: UUID, db: Session = Depends(get_db)):
    db_document = delete_document(db, document_id)
    if db_document is None:
        raise HTTPException(status_code=404, detail="Document not found")
    return db_document


# --- Router for Message ---
message_router = APIRouter()

# Create a message
@message_router.post("/", response_model=MessageOut)
def create_new_message(message: MessageCreate, db: Session = Depends(get_db)):
    return create_message(db, message)

# Get message by ID
@message_router.get("/{message_id}", response_model=MessageOut)
def read_message(message_id: UUID, db: Session = Depends(get_db)):
    db_message = get_message(db, message_id)
    if db_message is None:
        raise HTTPException(status_code=404, detail="Message not found")
    return db_message

# Get all messages
@message_router.get("/", response_model=List[MessageOut])
def read_all_messages(skip: int = 0, limit: int = 100, db: Session = Depends(get_db)):
    return get_all_messages(db, skip=skip, limit=limit)

# Update a message
@message_router.put("/{message_id}", response_model=MessageOut)
def update_existing_message(message_id: UUID, message: MessageUpdate, db: Session = Depends(get_db)):
    db_message = update_message(db, message_id, message)
    if db_message is None:
        raise HTTPException(status_code=404, detail="Message not found")
    return db_message

# Delete a message
@message_router.delete("/{message_id}", response_model=MessageOut)
def delete_existing_message(message_id: UUID, db: Session = Depends(get_db)):
    db_message = delete_message(db, message_id)
    if db_message is None:
        raise HTTPException(status_code=404, detail="Message not found")
    return db_message
