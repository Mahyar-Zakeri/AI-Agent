from typing import List
from uuid import UUID

from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session

from crud.zoody import create_account, get_account, get_all_accounts, update_account, delete_account
from crud.zoody import create_business, get_business, get_all_businesses, update_business
from crud.zoody import create_document, get_document, get_all_documents, update_document, delete_document
from crud.zoody import create_message
from database.postgres import get_db
from schema.zoody import AccountCreate, AccountUpdate, AccountOut
from schema.zoody import BusinessCreate, BusinessUpdate, BusinessOut
from schema.zoody import DocumentCreate, DocumentUpdate, DocumentOut
from schema.zoody import MessageCreate, MessageOut

router = APIRouter()


@router.post("/create-account/", response_model=AccountOut, tags=["accounts"])
def create_new_account(account: AccountCreate, db: Session = Depends(get_db)):
    return create_account(db, account)


# Get account by ID
@router.get("/get-account/{account_id}", response_model=AccountOut, tags=["accounts"])
def read_account(account_id: UUID, db: Session = Depends(get_db)):
    db_account = get_account(db, account_id)
    if db_account is None:
        raise HTTPException(status_code=404, detail="Account not found")
    return db_account


@router.get("/get-all-accounts/", response_model=List[AccountOut], tags=["accounts"])
def read_all_accounts(skip: int = 0, limit: int = 100, db: Session = Depends(get_db)):
    return get_all_accounts(db, skip=skip, limit=limit)


@router.put("/update-account/{account_id}", response_model=AccountOut, tags=["accounts"])
def update_existing_account(account_id: UUID, account: AccountUpdate, db: Session = Depends(get_db)):
    db_account = update_account(db, account_id, account)
    if db_account is None:
        raise HTTPException(status_code=404, detail="Account not found")
    return db_account


@router.delete("/delete-account/{account_id}", response_model=AccountOut, tags=["accounts"])
def delete_existing_account(account_id: UUID, db: Session = Depends(get_db)):
    db_account = delete_account(db, account_id)
    if db_account is None:
        raise HTTPException(status_code=404, detail="Account not found")
    return db_account


@router.post("/create-business/", response_model=BusinessOut, tags=["business"])
def create_new_business(business: BusinessCreate, db: Session = Depends(get_db)):
    return create_business(db, business)


@router.get("/get-business/{business_id}", response_model=BusinessOut, tags=["business"])
def read_business(business_id: UUID, db: Session = Depends(get_db)):
    db_business = get_business(db, business_id)
    if db_business is None:
        raise HTTPException(status_code=404, detail="Business not found")
    return db_business


@router.get("/get-all-businesses/", response_model=List[BusinessOut], tags=["business"])
def read_all_businesses(skip: int = 0, limit: int = 100, db: Session = Depends(get_db)):
    return get_all_businesses(db, skip=skip, limit=limit)


@router.put("/update-business/{business_id}", response_model=BusinessOut, tags=["business"])
def update_existing_business(business_id: UUID, business: BusinessUpdate, db: Session = Depends(get_db)):
    db_business = update_business(db, business_id, business)
    if db_business is None:
        raise HTTPException(status_code=404, detail="Business not found")
    return db_business


@router.post("/create-document/", response_model=DocumentOut, tags=["document"])
def create_new_document(document: DocumentCreate, db: Session = Depends(get_db)):
    return create_document(db, document)


@router.get("/get-document/{document_id}", response_model=DocumentOut, tags=["document"])
def read_document(document_id: UUID, db: Session = Depends(get_db)):
    db_document = get_document(db, document_id)
    if db_document is None:
        raise HTTPException(status_code=404, detail="Document not found")
    return db_document


@router.get("/get-all-documents/", response_model=List[DocumentOut], tags=["document"])
def read_all_documents(skip: int = 0, limit: int = 100, db: Session = Depends(get_db)):
    return get_all_documents(db, skip=skip, limit=limit)


@router.put("/update-document/{document_id}", response_model=DocumentOut, tags=["document"])
def update_existing_document(document_id: UUID, document: DocumentUpdate, db: Session = Depends(get_db)):
    db_document = update_document(db, document_id, document)
    if db_document is None:
        raise HTTPException(status_code=404, detail="Document not found")
    return db_document


@router.delete("/delete-document/{document_id}", response_model=DocumentOut, tags=["document"])
def delete_existing_document(document_id: UUID, db: Session = Depends(get_db)):
    db_document = delete_document(db, document_id)
    if db_document is None:
        raise HTTPException(status_code=404, detail="Document not found")
    return db_document


@router.post("/send-message/", response_model=MessageOut, tags=["message"])
def create_new_message(message: MessageCreate, db: Session = Depends(get_db)):
    return create_message(db, message)
