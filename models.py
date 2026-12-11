from sqlalchemy import Column, Integer, String

from database import Base


class EmployeeFeedback(Base):
    __tablename__ = "employee_feedback"

    feedback_id = Column(Integer, primary_key=True, index=True)
    employee_name = Column(String, nullable=False)
    department = Column(String, nullable=False)
    feedback_category = Column(String, nullable=False)
    rating = Column(Integer, nullable=False)
    comments = Column(String, nullable=False)
