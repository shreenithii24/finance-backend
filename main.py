from fastapi import FastAPI, Depends, Header, HTTPException
from sqlalchemy.orm import Session
from database import SessionLocal, engine, Base
import models, schemas, crud

Base.metadata.create_all(bind=engine)

app = FastAPI()


# DB Dependency
def get_db():
    db = SessionLocal()
    try:
        yield db
    finally:
        db.close()


# CREATE RECORD
@app.post("/records")
def create(record: schemas.RecordCreate,
           user_id: int = Header(),
           db: Session = Depends(get_db)):

    user = crud.get_user(db, user_id)

    if not user:
        raise HTTPException(status_code=404, detail="User not found")

    if user.status != "ACTIVE":
        raise HTTPException(status_code=403, detail="User inactive")

    if user.role != "ADMIN":
        raise HTTPException(status_code=403, detail="Not allowed")

    if record.amount <= 0:
        raise HTTPException(status_code=400, detail="Invalid amount")

    return crud.create_record(db, record)


@app.get("/records")
def read(user_id: int = Header(),
         type: str = None,
         category: str = None,
         db: Session = Depends(get_db)):

    user = crud.get_user(db, user_id)

    if not user:
        raise HTTPException(status_code=404, detail="User not found")

    if user.status != "ACTIVE":
        raise HTTPException(status_code=403, detail="User inactive")

    if user.role not in ["ADMIN", "ANALYST"]:
        raise HTTPException(status_code=403, detail="Not allowed")

    return crud.get_records(db, type, category)

# DASHBOARD
@app.get("/dashboard")
def dashboard(user_id: int = Header(),
              db: Session = Depends(get_db)):

    user = crud.get_user(db, user_id)

    if not user:
        raise HTTPException(status_code=404, detail="User not found")

    if user.status != "ACTIVE":
        raise HTTPException(status_code=403, detail="User inactive")

    if user.role not in ["ADMIN", "ANALYST", "VIEWER"]:
        raise HTTPException(status_code=403, detail="Not allowed")

    records = crud.get_records(db)

    income = 0
    expense = 0
    category_totals = {}

    for r in records:
        if r.type == "INCOME":
            income += r.amount
        else:
            expense += r.amount

        if r.category not in category_totals:
            category_totals[r.category] = 0

        category_totals[r.category] += r.amount

    return {
        "total_income": income,
        "total_expense": expense,
        "balance": income - expense,
        "category_breakdown": category_totals
    }

@app.post("/users")
def create_user(user: schemas.UserCreate,
                db: Session = Depends(get_db)):

    return crud.create_user(db, user)

@app.get("/users/{user_id}")
def get_user(user_id: int,
             db: Session = Depends(get_db)):

    user = crud.get_user(db, user_id)

    if not user:
        raise HTTPException(status_code=404, detail="User not found")

    return user

@app.put("/records/{id}")
def update_record(id: int,
                  record: schemas.RecordCreate,
                  user_id: int = Header(),
                  db: Session = Depends(get_db)):

    user = crud.get_user(db, user_id)

    if not user:
        raise HTTPException(status_code=404, detail="User not found")

    if user.status != "ACTIVE":
        raise HTTPException(status_code=403, detail="User inactive")

    if user.role != "ADMIN":
        raise HTTPException(status_code=403, detail="Not allowed")

    db_record = db.query(models.FinancialRecord).filter(models.FinancialRecord.id == id).first()

    if not db_record:
        raise HTTPException(status_code=404, detail="Record not found")

    for key, value in record.dict().items():
        setattr(db_record, key, value)

    db.commit()
    return db_record

@app.delete("/records/{id}")
def delete_record(id: int,
                  user_id: int = Header(),
                  db: Session = Depends(get_db)):

    user = crud.get_user(db, user_id)

    if not user:
        raise HTTPException(status_code=404, detail="User not found")

    if user.status != "ACTIVE":
        raise HTTPException(status_code=403, detail="User inactive")

    if user.role != "ADMIN":
        raise HTTPException(status_code=403, detail="Not allowed")

    db_record = db.query(models.FinancialRecord).filter(models.FinancialRecord.id == id).first()

    if not db_record:
        raise HTTPException(status_code=404, detail="Record not found")

    db.delete(db_record)
    db.commit()

    return {"message": "Deleted successfully"}