from pydantic import BaseModel, Field, EmailStr
from typing import Optional, Literal
from datetime import datetime

# Auth
class UserCreate(BaseModel):
    email: EmailStr
    password: str
    full_name: str
    role: Literal["agent","supervisor","client"] = "agent"

class UserOut(BaseModel):
    id: int
    email: EmailStr
    full_name: str
    role: str

    class Config:
        from_attributes = True

class LoginIn(BaseModel):
    email: EmailStr
    password: str

class TokenOut(BaseModel):
    access_token: str
    token_type: str = "bearer"

# Client
class ClientCreate(BaseModel):
    name: str
    country: str = "CA"
    phone: Optional[str] = None

class ClientOut(BaseModel):
    id: int
    name: str
    country: str
    phone: Optional[str]

    class Config:
        from_attributes = True

# Transaction
class TransactionCreate(BaseModel):
    client_id: int
    service: Literal["RIA","WU","MG"]
    amount: float = Field(gt=0)
    currency: str = "CAD"
    reference: str

class TransactionOut(BaseModel):
    id: int
    client: ClientOut
    agent_id: int
    service: str
    amount: float
    currency: str
    reference: str
    status: str
    created_at: datetime

    class Config:
        from_attributes = True

class TransactionSearch(BaseModel):
    client_name: Optional[str] = None
    service: Optional[str] = None
    status: Optional[str] = None
    date_from: Optional[datetime] = None
    date_to: Optional[datetime] = None

# Dashboard
class TotalsOut(BaseModel):
    total_amount: float
    by_service: dict
    by_currency: dict
