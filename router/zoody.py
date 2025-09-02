import logging
from typing import List

from fastapi import APIRouter, Depends, HTTPException, Response
from fastapi.responses import JSONResponse
from sqlalchemy.orm import Session

from crud.zoody import (
    get_business_total_spent,
    get_account_total_spent,
    get_account_total_use,
    create_account, get_account, get_all_accounts,
    update_account, delete_account,
    create_business, update_business,
    create_document, get_document, get_all_documents, update_document, delete_document,
    create_message
)
from database.postgres import get_db
from model.zoody import Business
from modules import chatai
from modules.security import get_current_business, require_admin
from schema.zoody import (
    AccountCreate, AccountUpdate, AccountOut,
    BusinessCreate, BusinessUpdate, BusinessOut,
    DocumentCreate, DocumentUpdate, DocumentOut,
    MessageCreate, MessageOut
)

router = APIRouter()
logger = logging.getLogger(__name__)


# ---------- ACCOUNTS
@router.post("/create-account/", response_model=AccountOut, tags=["accounts"])
def create_new_account(
        account: AccountCreate,
        db: Session = Depends(get_db),
        current: Business = Depends(get_current_business),
):
    return create_account(db, account, current.id)


@router.get("/get-account/{account_id}", response_model=AccountOut, tags=["accounts"])
def read_account(
        account_id: int,
        db: Session = Depends(get_db),
        current: Business = Depends(get_current_business),
):
    if current.admin:
        account = get_account(db, account_id)
    else:
        account = get_account(db, account_id, current.id)
    if not account:
        raise HTTPException(status_code=404, detail="Account not found!")
    return account


@router.get("/get-all-accounts/", response_model=List[AccountOut], tags=["accounts"])
def read_all_accounts(
        skip: int = 0,
        limit: int = 100,
        db: Session = Depends(get_db),
        current: Business = Depends(get_current_business),
):
    if current.admin:
        return get_all_accounts(db, skip=skip, limit=limit)
    return get_all_accounts(db, skip=skip, limit=limit, business_id=current.id)


@router.put("/update-account/{account_id}", response_model=AccountOut, tags=["accounts"])
def update_existing_account(
        account_id: int,
        account: AccountUpdate,
        db: Session = Depends(get_db),
        current: Business = Depends(get_current_business),
):
    db_account = get_account(db, account_id, current.id)
    if db_account is None:
        raise HTTPException(status_code=404, detail="Account not found!")
    return update_account(db, account_id, account)


@router.delete("/delete-account/{account_id}", response_model=AccountOut, tags=["accounts"])
def delete_existing_account(
        account_id: int,
        db: Session = Depends(get_db),
        current: Business = Depends(get_current_business),
):
    db_account = get_account(db, account_id, current.id)
    if db_account is None:
        raise HTTPException(status_code=404, detail="Account not found!")
    return delete_account(db, account_id)


# ---------- BUSINESSES (admin-only)
@router.post("/create-business/", response_model=BusinessOut, tags=["business"])
def create_new_business(
        business: BusinessCreate,
        db: Session = Depends(get_db),
        _: Business = Depends(require_admin),
):
    return create_business(db, business)


@router.put("/update-business/{business_id}", response_model=BusinessOut, tags=["business"])
def update_existing_business(
        business_id: int,
        business: BusinessUpdate,
        db: Session = Depends(get_db),
        _: Business = Depends(require_admin),
):
    db_business = update_business(db, business_id, business)
    if db_business is None:
        raise HTTPException(status_code=404, detail="Business not found")
    return db_business


# ---------- DOCUMENTS
@router.post("/create-document/", response_model=DocumentOut, tags=["document"])
def create_new_document(
        document: DocumentCreate,
        db: Session = Depends(get_db),
        current: Business = Depends(get_current_business),
):
    acc = get_account(db, document.account_id) if current.admin else get_account(db, document.account_id, current.id)
    if not acc:
        raise HTTPException(status_code=404, detail="Account not found!")
    if not acc.enabled:
        raise HTTPException(status_code=403, detail="Account doesn't exist!")

    doc = create_document(db, document)
    chatai.on_document_added(doc)
    return doc


@router.get("/get-document/{document_id}", response_model=DocumentOut, tags=["document"])
def read_document(
        document_id: int,
        db: Session = Depends(get_db),
        current: Business = Depends(get_current_business),
):
    db_document = get_document(db, document_id, current.id)
    if db_document is None:
        raise HTTPException(status_code=404, detail="Document not found!")
    return db_document


@router.get("/get-all-documents/", response_model=List[DocumentOut], tags=["document"])
def read_all_documents(
        account_id: int,
        skip: int = 0, limit: int = 100,
        db: Session = Depends(get_db),
        current: Business = Depends(get_current_business),
):
    if current.admin:
        return get_all_documents(db, account_id, skip=skip, limit=limit)
    return get_all_documents(db, account_id, skip=skip, limit=limit, business_id=current.id)


@router.put("/update-document/{document_id}", response_model=DocumentOut, tags=["document"])
def update_existing_document(
        document_id: int, document: DocumentUpdate,
        db: Session = Depends(get_db),
        current: Business = Depends(get_current_business),
):
    db_document = get_document(db, document_id, current.id)
    if db_document is None:
        raise HTTPException(status_code=404, detail="Document not found")
    return update_document(db, document_id, document)


@router.delete("/delete-document/{document_id}", response_model=DocumentOut, tags=["document"])
def delete_existing_document(
        document_id: int,
        db: Session = Depends(get_db),
        current: Business = Depends(get_current_business),
):
    db_document = get_document(db, document_id, current.id)
    if db_document is None:
        raise HTTPException(status_code=404, detail="Document not found")
    return delete_document(db, document_id)


# ---------- MESSAGES
@router.post("/send-message/", response_model=MessageOut, tags=["message"])
def create_new_message(
        message: MessageCreate,
        db: Session = Depends(get_db),
        current: Business = Depends(get_current_business),
):
    acc = get_account(db, message.account_id) if current.admin else get_account(db, message.account_id, current.id)
    if not acc:
        raise HTTPException(status_code=404, detail="Account not found!")
    if not acc.enabled:
        raise HTTPException(status_code=403, detail="Account doesn't exist!")
    docs = get_all_documents(db, message.account_id)
    msg = create_message(db, message)
    try:
        result = chatai.on_message_submitted(db, msg, docs)

    except Exception as e:
        logger.exception(e)
        return Response(status_code=410, content=str(e))
    if result is None:
        return Response(status_code=204)
    return JSONResponse(status_code=201, content={"reply": result})


# ---------- BILLING
@router.get("/business/{business_id}/spent", tags=["billing"])
def business_spent(
        business_id: int,
        db: Session = Depends(get_db),
        _: Business = Depends(require_admin),
):
    total_irt = get_business_total_spent(db, business_id)
    return {"business_id": business_id, "total_spent_irt": total_irt}


@router.get("/account/{account_id}/spent", tags=["billing"])
def account_spent(
        account_id: int,
        db: Session = Depends(get_db),
        _: Business = Depends(require_admin),
):
    total_irt = get_account_total_spent(db, account_id)
    total_use = get_account_total_use(db, account_id)
    return {"account_id": account_id, "total_spent_irt": total_irt, "total_use": total_use}
