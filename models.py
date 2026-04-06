from sqlalchemy import Column, Integer, String, Float, Date
from database import Base

class User(Base):
    __tablename__ = "users"

    id = Column(Integer, primary_key=True)
    name = Column(String)
    email = Column(String)
    role = Column(String)  # VIEWER, ANALYST, ADMIN
    status = Column(String)


class FinancialRecord(Base):
    __tablename__ = "records"

    id = Column(Integer, primary_key=True)
    amount = Column(Float)
    type = Column(String)  # INCOME, EXPENSE
    category = Column(String)
    date = Column(Date)
    notes = Column(String)