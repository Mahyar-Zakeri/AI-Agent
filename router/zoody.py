import logging
from typing import List

from fastapi import APIRouter, Depends, HTTPException, Response, status
from modules.security import get_current_business, require_admin, create_business_token
from sqlalchemy.orm import Session

from crud.zoody import (
    adjust_business_subscription,
    get_business_total_spent,
    get_account_total_spent,
    create_account, get_account, get_all_accounts,
    update_account, delete_account,
    create_business, update_business,
    create_document, get_document, get_all_documents, update_document, delete_document,
    create_message
)
from database.postgres import get_db
from model.zoody import Business, Account
from modules import chatai
from schema.zoody import (
    AccountCreate, AccountUpdate, AccountOut,
    BusinessCreate, BusinessUpdate, BusinessOut,
    DocumentCreate, DocumentUpdate, DocumentOut,
    MessageCreate, MessageOut, SubscriptionAmount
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
    if not current.admin:
        account.business_id = current.id
    return create_account(db, account)


@router.get("/get-account/{account_id}", response_model=AccountOut, tags=["accounts"])
def read_account(
        account_id: int,
        db: Session = Depends(get_db),
        current: Business = Depends(get_current_business),
):
    db_account = get_account(db, account_id)
    if db_account is None or db_account.enabled is False:
        raise HTTPException(status_code=404, detail="Account not found or is disabled")
    if not current.admin and db_account.business_id != current.id:
        raise HTTPException(status_code=403, detail="Forbidden")
    return db_account


@router.get("/get-all-accounts/", response_model=List[AccountOut], tags=["accounts"])
def read_all_accounts(
        skip: int = 0,
        limit: int = 100,
        db: Session = Depends(get_db),
        current: Business = Depends(get_current_business),
):
    if current.admin:
        return get_all_accounts(db, skip=skip, limit=limit)
    # only own accounts
    return db.query(Account).filter(Account.enabled == True, Account.business_id == current.id) \
        .offset(skip).limit(limit).all()


@router.put("/update-account/{account_id}", response_model=AccountOut, tags=["accounts"])
def update_existing_account(
        account_id: int,
        account: AccountUpdate,
        db: Session = Depends(get_db),
        current: Business = Depends(get_current_business),
):
    db_account = get_account(db, account_id)
    if db_account is None:
        raise HTTPException(status_code=404, detail="Account not found")
    if not current.admin and db_account.business_id != current.id:
        raise HTTPException(status_code=403, detail="Forbidden")
    return update_account(db, account_id, account)


@router.delete("/delete-account/{account_id}", response_model=AccountOut, tags=["accounts"])
def delete_existing_account(
        account_id: int,
        db: Session = Depends(get_db),
        current: Business = Depends(get_current_business),
):
    db_account = get_account(db, account_id)
    if db_account is None:
        raise HTTPException(status_code=404, detail="Account not found")
    if not current.admin and db_account.business_id != current.id:
        raise HTTPException(status_code=403, detail="Forbidden")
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
    # validate account ownership unless admin
    acc = db.query(Account).filter(Account.id == document.account_id).first()
    if not acc:
        raise HTTPException(status_code=404, detail="Account not found")
    if not current.admin and acc.business_id != current.id:
        raise HTTPException(status_code=403, detail="Forbidden")
    document = create_document(db, document)
    chatai.on_document_added(document)
    return document


@router.get("/get-document/{document_id}", response_model=DocumentOut, tags=["document"])
def read_document(
        document_id: int,
        db: Session = Depends(get_db),
        current: Business = Depends(get_current_business),
):
    db_document = get_document(db, document_id)
    if db_document is None:
        raise HTTPException(status_code=404, detail="Document not found")
    # check ownership via account
    acc = db.query(Account).filter(Account.id == db_document.account_id).first()
    if not current.admin and acc and acc.business_id != current.id:
        raise HTTPException(status_code=403, detail="Forbidden")
    return db_document


@router.get("/get-all-documents/", response_model=List[DocumentOut], tags=["document"])
def read_all_documents(
        skip: int = 0, limit: int = 100,
        db: Session = Depends(get_db),
        current: Business = Depends(get_current_business),
):
    if current.admin:
        return get_all_documents(db, skip=skip, limit=limit)
    # join via account owner
    return db.execute(
        """
        SELECT d.id, d.name, d.content, d.account_id, d.created_at, d.updated_at
        FROM documents d
        JOIN accounts a ON a.id = d.account_id
        WHERE a.business_id = :bid
        ORDER BY d.id
        OFFSET :sk LIMIT :lm
        """, {"bid": current.id, "sk": skip, "lm": limit}
    ).fetchall()


@router.put("/update-document/{document_id}", response_model=DocumentOut, tags=["document"])
def update_existing_document(
        document_id: int, document: DocumentUpdate,
        db: Session = Depends(get_db),
        current: Business = Depends(get_current_business),
):
    db_document = get_document(db, document_id)
    if db_document is None:
        raise HTTPException(status_code=404, detail="Document not found")
    acc = db.query(Account).filter(Account.id == db_document.account_id).first()
    if not current.admin and acc and acc.business_id != current.id:
        raise HTTPException(status_code=403, detail="Forbidden")
    return update_document(db, document_id, document)


@router.delete("/delete-document/{document_id}", response_model=DocumentOut, tags=["document"])
def delete_existing_document(
        document_id: int,
        db: Session = Depends(get_db),
        current: Business = Depends(get_current_business),
):
    db_document = get_document(db, document_id)
    if db_document is None:
        raise HTTPException(status_code=404, detail="Document not found")
    acc = db.query(Account).filter(Account.id == db_document.account_id).first()
    if not current.admin and acc and acc.business_id != current.id:
        raise HTTPException(status_code=403, detail="Forbidden")
    return delete_document(db, document_id)


# ---------- MESSAGES
@router.post("/send-message/", response_model=MessageOut, tags=["message"])
def create_new_message(
        message: MessageCreate,
        db: Session = Depends(get_db),
        current: Business = Depends(get_current_business),
):
    acc = db.query(Account).filter(Account.id == message.account_id).first()
    if not acc:
        raise HTTPException(status_code=404, detail="Account not found")
    if not current.admin and acc.business_id != current.id:
        raise HTTPException(status_code=403, detail="Forbidden")

    message = create_message(db, message)
    try:
        result = chatai.on_message_submitted(db, message)
    except Exception as e:
        logger.exception(e)
        return Response(status_code=410, content=str(e))
    if result is None:
        return Response(status_code=204)
    return Response(status_code=201, content=result)


# ---------- BILLING
@router.post("/business/{business_id}/subscription/add", tags=["billing"])
def add_business_subscription(
        business_id: int,
        body: SubscriptionAmount,
        db: Session = Depends(get_db),
        current: Business = Depends(get_current_business),
):
    if body.amount <= 0:
        raise HTTPException(status_code=400, detail="amount must be > 0")
    if not current.admin and current.id != business_id:
        raise HTTPException(status_code=403, detail="Forbidden")
    biz = adjust_business_subscription(db, business_id, amount=body.amount)
    return {"business_id": biz.id, "subscription": biz.subscription}


@router.post("/business/{business_id}/subscription/subtract", tags=["billing"])
def subtract_business_subscription(
        business_id: int,
        body: SubscriptionAmount,
        db: Session = Depends(get_db),
        current: Business = Depends(get_current_business),
):
    if body.amount <= 0:
        raise HTTPException(status_code=400, detail="amount must be > 0")
    if not current.admin and current.id != business_id:
        raise HTTPException(status_code=403, detail="Forbidden")
    biz = adjust_business_subscription(db, business_id, amount=-body.amount)
    return {"business_id": biz.id, "subscription": biz.subscription}


@router.get("/business/{business_id}/spent", tags=["billing"])
def business_spent(
        business_id: int,
        db: Session = Depends(get_db),
        current: Business = Depends(get_current_business),
):
    if not current.admin and current.id != business_id:
        raise HTTPException(status_code=403, detail="Forbidden")
    total_irt = get_business_total_spent(db, business_id)
    return {"business_id": business_id, "total_spent_irt": total_irt}


@router.get("/account/{account_id}/spent", tags=["billing"])
def account_spent(
        account_id: int,
        db: Session = Depends(get_db),
        current: Business = Depends(get_current_business),
):
    acc = db.query(Account).filter(Account.id == account_id).first()
    if not acc:
        raise HTTPException(status_code=404, detail="Account not found")
    if not current.admin and acc.business_id != current.id:
        raise HTTPException(status_code=403, detail="Forbidden")
    total_irt = get_account_total_spent(db, account_id)
    return {"account_id": account_id, "total_spent_irt": total_irt}
