# crud.py
from sqlalchemy.orm import Session
from uuid import UUID
from model.zoody import Account, Business, Document, Message
from schema.zoody import AccountCreate, AccountUpdate, BusinessCreate, BusinessUpdate, DocumentCreate, DocumentUpdate, MessageCreate, MessageUpdate

# --- CRUD for Account ---
# Create new account
def create_account(db: Session, account: AccountCreate):
    db_account = Account(**account.dict())
    db.add(db_account)
    db.commit()
    db.refresh(db_account)
    return db_account

# Get an account by ID
def get_account(db: Session, account_id: UUID):
    return db.query(Account).filter(Account.id == account_id).first()

# Get all accounts
def get_all_accounts(db: Session, skip: int = 0, limit: int = 100):
    return db.query(Account).offset(skip).limit(limit).all()

# Update an account
def update_account(db: Session, account_id: UUID, account: AccountUpdate):
    db_account = db.query(Account).filter(Account.id == account_id).first()
    if db_account:
        for key, value in account.dict(exclude_unset=True).items():
            setattr(db_account, key, value)
        db.commit()
        db.refresh(db_account)
    return db_account

# Delete an account
def delete_account(db: Session, account_id: UUID):
    db_account = db.query(Account).filter(Account.id == account_id).first()
    if db_account:
        db.delete(db_account)
        db.commit()
    return db_account

# --- CRUD for Business ---
# Create a new business
def create_business(db: Session, business: BusinessCreate):
    db_business = Business(**business.dict())
    db.add(db_business)
    db.commit()
    db.refresh(db_business)
    return db_business

# Get a business by ID
def get_business(db: Session, business_id: UUID):
    return db.query(Business).filter(Business.id == business_id).first()

# Get all businesses
def get_all_businesses(db: Session, skip: int = 0, limit: int = 100):
    return db.query(Business).offset(skip).limit(limit).all()

# Update a business
def update_business(db: Session, business_id: UUID, business: BusinessUpdate):
    db_business = db.query(Business).filter(Business.id == business_id).first()
    if db_business:
        for key, value in business.dict(exclude_unset=True).items():
            setattr(db_business, key, value)
        db.commit()
        db.refresh(db_business)
    return db_business

# Delete a business
def delete_business(db: Session, business_id: UUID):
    db_business = db.query(Business).filter(Business.id == business_id).first()
    if db_business:
        db.delete(db_business)
        db.commit()
    return db_business

# --- CRUD for Document ---
# Create a new document
def create_document(db: Session, document: DocumentCreate):
    db_document = Document(**document.dict())
    db.add(db_document)
    db.commit()
    db.refresh(db_document)
    return db_document

# Get a document by ID
def get_document(db: Session, document_id: UUID):
    return db.query(Document).filter(Document.id == document_id).first()

# Get all documents
def get_all_documents(db: Session, skip: int = 0, limit: int = 100):
    return db.query(Document).offset(skip).limit(limit).all()

# Update a document
def update_document(db: Session, document_id: UUID, document: DocumentUpdate):
    db_document = db.query(Document).filter(Document.id == document_id).first()
    if db_document:
        for key, value in document.dict(exclude_unset=True).items():
            setattr(db_document, key, value)
        db.commit()
        db.refresh(db_document)
    return db_document

# Delete a document
def delete_document(db: Session, document_id: UUID):
    db_document = db.query(Document).filter(Document.id == document_id).first()
    if db_document:
        db.delete(db_document)
        db.commit()
    return db_document

# --- CRUD for Message ---
# Create a new message
def create_message(db: Session, message: MessageCreate):
    db_message = Message(**message.dict())
    db.add(db_message)
    db.commit()
    db.refresh(db_message)
    return db_message

# Get a message by ID
def get_message(db: Session, message_id: UUID):
    return db.query(Message).filter(Message.id == message_id).first()

# Get all messages
def get_all_messages(db: Session, skip: int = 0, limit: int = 100):
    return db.query(Message).offset(skip).limit(limit).all()

# Update a message
def update_message(db: Session, message_id: UUID, message: MessageUpdate):
    db_message = db.query(Message).filter(Message.id == message_id).first()
    if db_message:
        for key, value in message.dict(exclude_unset=True).items():
            setattr(db_message, key, value)
        db.commit()
        db.refresh(db_message)
    return db_message

# Delete a message
def delete_message(db: Session, message_id: UUID):
    db_message = db.query(Message).filter(Message.id == message_id).first()
    if db_message:
        db.delete(db_message)
        db.commit()
    return db_message
