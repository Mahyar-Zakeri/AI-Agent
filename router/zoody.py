from typing import List
from fastapi import APIRouter, Depends, HTTPException, Response
from sqlalchemy.orm import Session

from crud.zoody import create_account, get_account, get_all_accounts, update_account, delete_account
from crud.zoody import create_business, update_business
from crud.zoody import create_document, get_document, get_all_documents, update_document, delete_document, \
    get_all_businesses
from crud.zoody import create_message
from database.postgres import get_db
from schema.zoody import AccountCreate, AccountUpdate, AccountOut
from schema.zoody import BusinessCreate, BusinessUpdate, BusinessOut
from schema.zoody import DocumentCreate, DocumentUpdate, DocumentOut
from schema.zoody import MessageCreate, MessageOut
from modules import chatai

router = APIRouter()


@router.post("/create-account/", response_model=AccountOut, tags=["accounts"])
def create_new_account(account: AccountCreate, db: Session = Depends(get_db)):
    return create_account(db, account)


@router.get("/get-account/{account_id}", response_model=AccountOut, tags=["accounts"])
def read_account(account_id: int, db: Session = Depends(get_db)):
    db_account = get_account(db, account_id)
    if db_account is None or db_account.enabled == False:
        raise HTTPException(status_code=404, detail="Account not found or is disabled")
    return db_account


@router.get("/get-all-accounts/", response_model=List[AccountOut], tags=["accounts"])
def read_all_accounts(skip: int = 0, limit: int = 100, db: Session = Depends(get_db)):
    return get_all_accounts(db, skip=skip, limit=limit)


@router.put("/update-account/{account_id}", response_model=AccountOut, tags=["accounts"])
def update_existing_account(account_id: int, account: AccountUpdate, db: Session = Depends(get_db)):
    db_account = update_account(db, account_id, account)
    if db_account is None:
        raise HTTPException(status_code=404, detail="Account not found")
    return db_account


@router.delete("/delete-account/{account_id}", response_model=AccountOut, tags=["accounts"])
def delete_existing_account(account_id: int, db: Session = Depends(get_db)):
    db_account = delete_account(db, account_id)
    if db_account is None:
        raise HTTPException(status_code=404, detail="Account not found")
    return db_account


@router.post("/create-business/", response_model=BusinessOut, tags=["business"])
def create_new_business(business: BusinessCreate, db: Session = Depends(get_db)):
    return create_business(db, business)


@router.put("/update-business/{business_id}", response_model=BusinessOut, tags=["business"])
def update_existing_business(business_id: int, business: BusinessUpdate, db: Session = Depends(get_db)):
    db_business = update_business(db, business_id, business)
    if db_business is None:
        raise HTTPException(status_code=404, detail="Business not found")
    return db_business


@router.post("/create-document/", response_model=DocumentOut, tags=["document"])
def create_new_document(document: DocumentCreate, db: Session = Depends(get_db)):
    document = create_document(db, document)
    chatai.on_document_added(document)
    return document


@router.get("/get-document/{document_id}", response_model=DocumentOut, tags=["document"])
def read_document(document_id: int, db: Session = Depends(get_db)):
    db_document = get_document(db, document_id)
    if db_document is None:
        raise HTTPException(status_code=404, detail="Document not found")
    return db_document


@router.get("/get-all-documents/", response_model=List[DocumentOut], tags=["document"])
def read_all_documents(skip: int = 0, limit: int = 100, db: Session = Depends(get_db)):
    return get_all_documents(db, skip=skip, limit=limit)


@router.put("/update-document/{document_id}", response_model=DocumentOut, tags=["document"])
def update_existing_document(document_id: int, document: DocumentUpdate, db: Session = Depends(get_db)):
    db_document = update_document(db, document_id, document)
    if db_document is None:
        raise HTTPException(status_code=404, detail="Document not found")
    return db_document


@router.delete("/delete-document/{document_id}", response_model=DocumentOut, tags=["document"])
def delete_existing_document(document_id: int, db: Session = Depends(get_db)):
    db_document = delete_document(db, document_id)
    if db_document is None:
        raise HTTPException(status_code=404, detail="Document not found")
    return db_document


@router.post("/send-message/", response_model=MessageOut, tags=["message"])
def create_new_message(message: MessageCreate, db: Session = Depends(get_db)):
    message = create_message(db, message)
    try:
        result = chatai.on_message_submitted(db, message)
    except Exception as e:
        return Response(status_code=410, content=str(e))
    if result is None:
        return Response(status_code=204)
    return Response(status_code=201, content=result)
