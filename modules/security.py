import os
import logging
from datetime import datetime, timedelta
from typing import Optional

from fastapi import Depends, HTTPException, status
from fastapi.security import HTTPBearer, HTTPAuthorizationCredentials
from jose import jwt, JWTError
from sqlalchemy.orm import Session

from database.postgres import get_db
from model.zoody import Business

logger = logging.getLogger(__name__)

JWT_SECRET = os.getenv("JWT_SECRET", "CHANGE_ME")
JWT_ALGORITHM = os.getenv("JWT_ALGORITHM", "HS256")
JWT_EXPIRE_DAYS = int(os.getenv("JWT_EXPIRE_DAYS", "365"))

security = HTTPBearer()


def create_business_token(
        business_id: int, business_name: str, expire_days: Optional[int] = None
) -> str:
    exp_days = expire_days if expire_days is not None else JWT_EXPIRE_DAYS
    expire = datetime.now() + timedelta(days=exp_days)
    payload = {
        "sub": str(business_id),
        "name": str(business_name),
        "type": "business",
        "iat": int(datetime.now().timestamp()),
        "exp": int(expire.timestamp()),
    }
    return jwt.encode(payload, JWT_SECRET, algorithm=JWT_ALGORITHM)


def get_current_business(
        credentials: HTTPAuthorizationCredentials = Depends(security),
        db: Session = Depends(get_db),
) -> Business:
    token = credentials.credentials
    try:
        payload = jwt.decode(token, JWT_SECRET, algorithms=[JWT_ALGORITHM])
        sub = payload.get("sub")
        typ = payload.get("type")
        if typ != "business" or sub is None or sub == "None":
            raise HTTPException(status_code=status.HTTP_401_UNAUTHORIZED, detail="Invalid token (1)")
        biz = db.query(Business).filter(Business.id == int(sub)).first()
        if not biz:
            raise HTTPException(status_code=status.HTTP_401_UNAUTHORIZED, detail="Invalid token (2)")
        return biz
    except JWTError as e:
        logger.error(e)
        raise HTTPException(status_code=status.HTTP_401_UNAUTHORIZED, detail="Invalid token (3)")


def require_admin(biz: Business = Depends(get_current_business)) -> Business:
    if not biz.admin:
        raise HTTPException(status_code=status.HTTP_403_FORBIDDEN, detail="Admin only")
    return biz
