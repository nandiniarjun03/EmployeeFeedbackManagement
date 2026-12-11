from fastapi import Depends, FastAPI, HTTPException
from sqlalchemy.orm import Session

import crud
import models
import schemas
from database import Base, engine, get_db

Base.metadata.create_all(bind=engine)

app = FastAPI(title="Employee Feedback Management System")


def find_feedback_or_404(db: Session, feedback_id: int):
    feedback = crud.get_feedback_by_id(db, feedback_id)
    if feedback is None:
        raise HTTPException(status_code=404, detail=f"Feedback with ID {feedback_id} not found")
    return feedback


@app.get("/")
def home():
    return {"message": "Employee Feedback Management System is running"}


@app.post("/feedback", response_model=schemas.FeedbackResponse, status_code=201)
def create_feedback(feedback_data: schemas.FeedbackCreate, db: Session = Depends(get_db)):
    return crud.create_feedback(db, feedback_data)


@app.get("/feedback", response_model=list[schemas.FeedbackResponse])
def get_all_feedback(db: Session = Depends(get_db)):
    return crud.get_all_feedback(db)


@app.get("/feedback/department/{department}", response_model=list[schemas.FeedbackResponse])
def get_feedback_by_department(department: str, db: Session = Depends(get_db)):
    return crud.get_feedback_by_department(db, department)


@app.get("/feedback/{feedback_id}", response_model=schemas.FeedbackResponse)
def get_feedback(feedback_id: int, db: Session = Depends(get_db)):
    return find_feedback_or_404(db, feedback_id)


@app.put("/feedback/{feedback_id}", response_model=schemas.FeedbackResponse)
def update_feedback(feedback_id: int, feedback_data: schemas.FeedbackUpdate, db: Session = Depends(get_db)):
    feedback = find_feedback_or_404(db, feedback_id)
    return crud.update_feedback(db, feedback, feedback_data)


@app.delete("/feedback/{feedback_id}")
def delete_feedback(feedback_id: int, db: Session = Depends(get_db)):
    feedback = find_feedback_or_404(db, feedback_id)
    crud.delete_feedback(db, feedback)
    return {"message": f"Feedback with ID {feedback_id} deleted successfully"}
