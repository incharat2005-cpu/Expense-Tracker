from fastapi import FastAPI, Depends
from fastapi.middleware.cors import CORSMiddleware
from sqlalchemy.orm import Session
from pydantic import BaseModel
import database as db

# Initialize Database
db.Base.metadata.create_all(bind=db.engine)

app = FastAPI()

# Allow your HTML file to communicate with the Python server
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_methods=["*"],
    allow_headers=["*"],
)

class ExpenseCreate(BaseModel):
    title: str
    amount: float
    category: str

def get_db():
    session = db.SessionLocal()
    try:
        yield session
    finally:
        session.close()

@app.get("/expenses")
def get_expenses(s: Session = Depends(get_db)):
    return s.query(db.Expense).all()

@app.post("/add")
def add_expense(expense: ExpenseCreate, s: Session = Depends(get_db)):
    new_expense = db.Expense(title=expense.title, amount=expense.amount, category=expense.category)
    s.add(new_expense)
    s.commit()
    s.refresh(new_expense)
    return new_expense

@app.delete("/delete/{id}")
def delete_expense(id: int, s: Session = Depends(get_db)):
    item = s.query(db.Expense).filter(db.Expense.id == id).first()
    if item:
        s.delete(item)
        s.commit()
    return {"message": "Deleted"}