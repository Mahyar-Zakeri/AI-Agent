from fastapi import HTTPException, status
from sqlalchemy import func
from sqlalchemy.orm import Session

from model.zoody import Account, Business, Document, Message
from modules.security import create_business_token
from schema.zoody import AccountCreate, AccountUpdate, BusinessCreate, BusinessUpdate, DocumentCreate, DocumentUpdate, \
    MessageCreate, MessageUpdate


def create_account(db: Session, account: AccountCreate, business_id):
    db_business = db.query(Business).filter(Business.id == business_id).first()
    if not db_business:
        raise HTTPException(status_code=status.HTTP_400_BAD_REQUEST, detail="Business ID does not exist")
    db_account = Account(**account.dict())
    db_account.business_id = business_id
    db.add(db_account)
    db.commit()
    db.refresh(db_account)
    return db_account


def get_account(db: Session, account_id: int, business_id: int = None):
    if business_id:
        return db.query(Account).filter(
            Account.id == account_id
        ).filter(
            Account.business_id == business_id
        ).first()
    return db.query(Account).filter(Account.id == account_id).first()


def get_all_accounts(db: Session, skip: int = 0, limit: int = 100, business_id: int = None):
    if business_id:
        db.query(Account).filter(
            Account.enabled == True
        ).filter(
            Account.business_id == business_id
        ).offset(skip).limit(limit).all()
    return db.query(Account).filter(Account.enabled == True).offset(skip).limit(limit).all()


def update_account(db: Session, account_id: int, account: AccountUpdate):
    db_account = db.query(Account).filter(Account.id == account_id).first()
    if db_account:
        account_data = account.dict(exclude_unset=True)
        account_data.pop('name', None)
        account_data.pop('business_id', None)

        for key, value in account_data.items():
            setattr(db_account, key, value)

        db.add(db_account)
        db.commit()
        db.refresh(db_account)
    return db_account


def delete_account(db: Session, account_id: int):
    db_account = db.query(Account).filter(Account.id == account_id).first()
    if db_account:
        db_account.enabled = False
        db.commit()
        db.refresh(db_account)
    return db_account


def get_all_businesses(db: Session, skip: int = 0, limit: int = 100):
    return db.query(Business).offset(skip).limit(limit).all()


def create_business(db: Session, business: BusinessCreate):
    db_business = db.query(Business).filter(Business.name == business.name).first()
    if db_business:
        raise HTTPException(status_code=status.HTTP_400_BAD_REQUEST, detail="Business with this name already exists")

    db_business = Business(**business.dict())
    db.add(db_business)
    db.commit()
    db.refresh(db_business)
    created_business = db.query(Business).filter(Business.name == business.name).first()
    db_business.token = create_business_token(created_business.id, created_business.name)
    db.commit()
    db.refresh(db_business)
    return db_business


def update_business(db: Session, business_id: int, business: BusinessUpdate):
    db_business = db.query(Business).filter(Business.id == business_id).first()
    if db_business:
        for key, value in business.dict(exclude_unset=True).items():
            setattr(db_business, key, value)
        db_business.token = create_business_token(db_business.id, db_business.name)
        db.commit()
        db.refresh(db_business)
    return db_business


def delete_business(db: Session, business_id: int):
    db_business = db.query(Business).filter(Business.id == business_id).first()
    if db_business:
        db.delete(db_business)
        db.commit()
    return db_business


def create_document(db: Session, document: DocumentCreate):
    db_document = Document(**document.dict())
    db.add(db_document)
    db.commit()
    db.refresh(db_document)
    return db_document


def get_document(db: Session, document_id: int, business_id: int = None):
    if business_id:
        db.query(Document).filter(
            Document.id == document_id
        ).join(Account, Account.business_id == business_id).first()
    return db.query(Document).filter(Document.id == document_id).first()


def get_all_documents(db: Session, account_id, skip: int = 0, limit: int = 100, business_id: int = None):
    if business_id:
        db.query(Document).filter(
            Document.account_id == account_id
        ).join(Account, Account.business_id == business_id).offset(skip).limit(limit).all()
    return db.query(Document).filter(Document.account_id == account_id).offset(skip).limit(limit).all()

def fetch_all_documents(db: Session, skip: int = 0, limit: int = 100):
    return db.query(Document).offset(skip).limit(limit).all()


def update_document(db: Session, document_id: int, document: DocumentUpdate):
    db_document = db.query(Document).filter(Document.id == document_id).first()
    if db_document:
        for key, value in document.dict(exclude_unset=True).items():
            setattr(db_document, key, value)
        db.commit()
        db.refresh(db_document)
    return db_document


def delete_document(db: Session, document_id: int):
    db_document = db.query(Document).filter(Document.id == document_id).first()
    if db_document:
        db.delete(db_document)
        db.commit()
    return db_document


def create_message(db: Session, message: MessageCreate):
    db_message = Message(**message.dict())
    db.add(db_message)
    db.commit()
    db.refresh(db_message)
    return db_message


def get_message(db: Session, message_id: int):
    return db.query(Message).filter(Message.id == message_id).first()


def get_all_messages(db: Session, skip: int = 0, limit: int = 100):
    return db.query(Message).offset(skip).limit(limit).all()


def update_message(db: Session, message_id: int, message: MessageUpdate):
    db_message = db.query(Message).filter(Message.id == message_id).first()
    if db_message:
        for key, value in message.dict(exclude_unset=True).items():
            setattr(db_message, key, value)
        db.commit()
        db.refresh(db_message)
    return db_message


def delete_message(db: Session, message_id: int):
    db_message = db.query(Message).filter(Message.id == message_id).first()
    if db_message:
        db.delete(db_message)
        db.commit()
    return db_message


def get_business_total_spent(db: Session, business_id: int) -> float:
    total = (
        db.query(
            func.coalesce(
                func.sum(Message.completion_cost + Message.embedding_cost), 0.0
            )
        )
        .join(Account, Account.id == Message.account_id)
        .filter(Account.business_id == business_id)
        .scalar()
    )
    return float(total or 0.0)


def get_account_total_spent(db: Session, account_id: int) -> float:
    total = (
        db.query(
            func.coalesce(
                func.sum(Message.completion_cost + Message.embedding_cost), 0.0
            )
        )
        .filter(Message.account_id == account_id)
        .scalar()
    )
    return float(total or 0.0)


def get_account_total_use(db: Session, account_id: int) -> float:
    total = (
        db.query(
            func.coalesce(
                func.count(Message.id), 0
            )
        )
        .filter(Message.account_id == account_id)
        .scalar()
    )
    return int(total or 0)
