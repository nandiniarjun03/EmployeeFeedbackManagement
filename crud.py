from sqlalchemy import func
from sqlalchemy.orm import Session

import models
import schemas


def create_feedback(db: Session, feedback_data: schemas.FeedbackCreate):
    new_feedback = models.EmployeeFeedback(
        employee_name=feedback_data.employee_name,
        department=feedback_data.department,
        feedback_category=feedback_data.feedback_category,
        rating=feedback_data.rating,
        comments=feedback_data.comments,
    )
    db.add(new_feedback)
    db.commit()
    db.refresh(new_feedback)
    return new_feedback


def get_all_feedback(db: Session):
    return db.query(models.EmployeeFeedback).all()


def get_feedback_by_id(db: Session, feedback_id: int):
    return db.query(models.EmployeeFeedback).filter(models.EmployeeFeedback.feedback_id == feedback_id).first()


def update_feedback(db: Session, feedback: models.EmployeeFeedback, feedback_data: schemas.FeedbackUpdate):
    if feedback_data.rating is not None:
        feedback.rating = feedback_data.rating
    if feedback_data.comments is not None:
        feedback.comments = feedback_data.comments
    db.commit()
    db.refresh(feedback)
    return feedback


def delete_feedback(db: Session, feedback: models.EmployeeFeedback):
    db.delete(feedback)
    db.commit()


def get_feedback_by_department(db: Session, department: str):
    search_name = department.strip().lower()
    return db.query(models.EmployeeFeedback).filter(func.lower(models.EmployeeFeedback.department) == search_name).all()
