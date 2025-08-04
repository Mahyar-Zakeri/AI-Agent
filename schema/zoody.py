# schemas.py
from pydantic import BaseModel
from typing import Optional

# --- Item Schemas ---

class ItemBase(BaseModel):
    """
    Base Pydantic model for an Item.
    Contains shared attributes.
    """
    title: str
    description: Optional[str] = None

class ItemCreate(ItemBase):
    """
    Pydantic model for creating a new Item.
    Inherits from ItemBase.
    """
    pass

class Item(ItemBase):
    """
    Pydantic model for reading/returning an Item.
    Includes attributes that are present when reading data from the database.
    """
    id: int
    owner_id: int

    class Config:
        """
        Pydantic configuration to allow ORM mode.
        This lets Pydantic models be created from SQLAlchemy models.
        """
        from_attributes = True

# --- User Schemas ---

class UserBase(BaseModel):
    """
    Base Pydantic model for a User.
    Contains the email, which is common to all user-related schemas.
    """
    email: str

class UserCreate(UserBase):
    """
    Pydantic model for creating a new User.
    Includes the password field.
    """
    password: str

class User(UserBase):
    """
    Pydantic model for reading/returning a User.
    Includes fields that are safe to expose in an API response.
    """
    id: int
    is_active: bool
    items: list[Item] = [] # A list of items owned by the user

    class Config:
        """
        Pydantic configuration to allow ORM mode.
        """
        from_attributes = True
