from models import FinancialRecord
from models import User

def create_record(db, record):
    db_record = FinancialRecord(**record.dict())
    db.add(db_record)
    db.commit()
    db.refresh(db_record)
    return db_record


def get_records(db, type=None, category=None, start_date=None, end_date=None):
    query = db.query(FinancialRecord)

    if type:
        query = query.filter(FinancialRecord.type == type)

    if category:
        query = query.filter(FinancialRecord.category == category)

    if start_date:
        query = query.filter(FinancialRecord.date >= start_date)

    if end_date:
        query = query.filter(FinancialRecord.date <= end_date)

    return query.all()

def create_user(db, user):
    db_user = User(**user.dict())
    db.add(db_user)
    db.commit()
    db.refresh(db_user)
    return db_user


def get_user(db, user_id):
    return db.query(User).filter(User.id == user_id).first()