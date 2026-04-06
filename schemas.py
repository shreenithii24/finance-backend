from pydantic import BaseModel
from datetime import date

class RecordCreate(BaseModel):
    amount: float
    type: str
    category: str
    date: date
    notes: str

class UserCreate(BaseModel):
    name: str
    email: str
    role: str
    status: str