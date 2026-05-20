from pydantic import BaseModel, EmailStr, constr, conint, Field
from typing import Optional

# Product schemas
class ProductBase(BaseModel):
    title: str
    price: float
    count: int

class ProductCreate(ProductBase):
    pass

class ProductResponse(ProductBase):
    id: int
    description: str = ""

    class Config:
        from_attributes = True

class ProductUpdate(BaseModel):
    description: str

class User(BaseModel):
    username: str = Field(..., min_length=3, max_length=50)
    age: conint(gt=18, lt=150)
    email: EmailStr
    password: constr(min_length=8, max_length=16)
    phone: Optional[str] = 'Unknown'


class ErrorResponse(BaseModel):
    detail: str
    type: str