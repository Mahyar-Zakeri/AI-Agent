from typing import List
from uuid import UUID

from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session

from crud.zoody import create_account, get_account, get_all_accounts, update_account, delete_account
from crud.zoody import create_business, get_business, get_all_businesses, update_business, delete_business
from crud.zoody import create_document, get_document, get_all_documents, update_document, delete_document
from crud.zoody import create_message, get_message, get_all_messages, update_message, delete_message
from database.postgres import get_db
from schema.zoody import AccountCreate, AccountUpdate, AccountOut
from schema.zoody import BusinessCreate, BusinessUpdate, BusinessOut
from schema.zoody import DocumentCreate, DocumentUpdate, DocumentOut
from schema.zoody import MessageCreate, MessageUpdate, MessageOut

router = APIRouter()


@router.post("create-account/", response_model=AccountOut)
def create_new_account(account: AccountCreate, db: Session = Depends(get_db)):
    return create_account(db, account)


# Get account by ID
@router.get("get-account/{account_id}", response_model=AccountOut)
def read_account(account_id: UUID, db: Session = Depends(get_db)):
    db_account = get_account(db, account_id)
    if db_account is None:
        raise HTTPException(status_code=404, detail="Account not found")
    return db_account


@router.get("get-all-accounts/", response_model=List[AccountOut])
def read_all_accounts(skip: int = 0, limit: int = 100, db: Session = Depends(get_db)):
    return get_all_accounts(db, skip=skip, limit=limit)


@router.put("update-account/{account_id}", response_model=AccountOut)
def update_existing_account(account_id: UUID, account: AccountUpdate, db: Session = Depends(get_db)):
    db_account = update_account(db, account_id, account)
    if db_account is None:
        raise HTTPException(status_code=404, detail="Account not found")
    return db_account


@router.delete("delete-account/{account_id}", response_model=AccountOut)
def delete_existing_account(account_id: UUID, db: Session = Depends(get_db)):
    db_account = delete_account(db, account_id)
    if db_account is None:
        raise HTTPException(status_code=404, detail="Account not found")
    return db_account


@router.post("create-business/", response_model=BusinessOut)
def create_new_business(business: BusinessCreate, db: Session = Depends(get_db)):
    return create_business(db, business)


# Get business by ID
@router.get("/{business_id}", response_model=BusinessOut)
def read_business(business_id: UUID, db: Session = Depends(get_db)):
    db_business = get_business(db, business_id)
    if db_business is None:
        raise HTTPException(status_code=404, detail="Business not found")
    return db_business


# Get all businesses
@router.get("/", response_model=List[BusinessOut])
def read_all_businesses(skip: int = 0, limit: int = 100, db: Session = Depends(get_db)):
    return get_all_businesses(db, skip=skip, limit=limit)


# Update a business
@router.put("/{business_id}", response_model=BusinessOut)
def update_existing_business(business_id: UUID, business: BusinessUpdate, db: Session = Depends(get_db)):
    db_business = update_business(db, business_id, business)
    if db_business is None:
        raise HTTPException(status_code=404, detail="Business not found")
    return db_business


# Delete a business
@router.delete("/{business_id}", response_model=BusinessOut)
def delete_existing_business(business_id: UUID, db: Session = Depends(get_db)):
    db_business = delete_business(db, business_id)
    if db_business is None:
        raise HTTPException(status_code=404, detail="Business not found")
    return db_business


@router.post("/", response_model=DocumentOut)
def create_new_document(document: DocumentCreate, db: Session = Depends(get_db)):
    return create_document(db, document)


# Get document by ID
@router.get("/{document_id}", response_model=DocumentOut)
def read_document(document_id: UUID, db: Session = Depends(get_db)):
    db_document = get_document(db, document_id)
    if db_document is None:
        raise HTTPException(status_code=404, detail="Document not found")
    return db_document


# Get all documents
@router.get("/", response_model=List[DocumentOut])
def read_all_documents(skip: int = 0, limit: int = 100, db: Session = Depends(get_db)):
    return get_all_documents(db, skip=skip, limit=limit)


# Update a document
@router.put("/{document_id}", response_model=DocumentOut)
def update_existing_document(document_id: UUID, document: DocumentUpdate, db: Session = Depends(get_db)):
    db_document = update_document(db, document_id, document)
    if db_document is None:
        raise HTTPException(status_code=404, detail="Document not found")
    return db_document


# Delete a document
@router.delete("/{document_id}", response_model=DocumentOut)
def delete_existing_document(document_id: UUID, db: Session = Depends(get_db)):
    db_document = delete_document(db, document_id)
    if db_document is None:
        raise HTTPException(status_code=404, detail="Document not found")
    return db_document


@router.post("/", response_model=MessageOut)
def create_new_message(message: MessageCreate, db: Session = Depends(get_db)):
    return create_message(db, message)


# Get message by ID
@router.get("/{message_id}", response_model=MessageOut)
def read_message(message_id: UUID, db: Session = Depends(get_db)):
    db_message = get_message(db, message_id)
    if db_message is None:
        raise HTTPException(status_code=404, detail="Message not found")
    return db_message


# Get all messages
@router.get("/", response_model=List[MessageOut])
def read_all_messages(skip: int = 0, limit: int = 100, db: Session = Depends(get_db)):
    return get_all_messages(db, skip=skip, limit=limit)


# Update a message
@router.put("/{message_id}", response_model=MessageOut)
def update_existing_message(message_id: UUID, message: MessageUpdate, db: Session = Depends(get_db)):
    db_message = update_message(db, message_id, message)
    if db_message is None:
        raise HTTPException(status_code=404, detail="Message not found")
    return db_message


# Delete a message
@router.delete("/{message_id}", response_model=MessageOut)
def delete_existing_message(message_id: UUID, db: Session = Depends(get_db)):
    db_message = delete_message(db, message_id)
    if db_message is None:
        raise HTTPException(status_code=404, detail="Message not found")
    return db_message
