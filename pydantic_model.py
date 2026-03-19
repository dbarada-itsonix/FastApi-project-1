from datetime import date
from typing import Optional
from pydantic import BaseModel

class UserCreate(BaseModel):
    first_name: str
    last_name: str
    position: Optional[str] = None
    birth_date: Optional[date] = None
    comment: Optional[str] = None

class UserUpdate(BaseModel):
    first_name: Optional[str] = None
    last_name: Optional[str] =None
    position: Optional[str] = None
    birth_date: Optional[date] = None
    comment: Optional[str] = None