from fastapi import APIRouter, Depends, HTTPException, status
from sqlmodel import Session, select
from typing import List
from datetime import datetime

# اپنے پروجیکٹ کے دوسرے حصوں کو امپورٹ کریں
from ..database import get_session
from ..models import Student, Attendance, Fee, Exam
from ..auth import oauth2_scheme

router = APIRouter(
    prefix="/students",
    tags=["Students"],
    dependencies=[Depends(oauth2_scheme)]  # اب اس پورے راؤٹر کے لیے ٹوکن لازمی ہے
)

# --- 1. اسٹوڈنٹ کے بنیادی روٹس (CRUD) ---

@router.post("/", response_model=Student)
def create_student(student: Student, session: Session = Depends(get_session)):
    session.add(student)
    session.commit()
    session.refresh(student)
    return student

@router.get("/", response_model=List[Student])
def get_students(session: Session = Depends(get_session)):
    return session.exec(select(Student)).all()

@router.get("/{student_id}")
def get_student_details(student_id: int, session: Session = Depends(get_session)):
    student = session.get(Student, student_id)
    if not student:
        raise HTTPException(status_code=404, detail="Student not found")
    return {
        "student": student,
        "attendances": student.attendances,
        "fees": student.fees,
        "exams": student.exams
    }

@router.put("/{student_id}", response_model=Student)
def update_student(student_id: int, updated_data: Student, session: Session = Depends(get_session)):
    db_student = session.get(Student, student_id)
    if not db_student:
        raise HTTPException(status_code=404, detail="Student not found")
    
    student_data = updated_data.model_dump(exclude_unset=True)
    for key, value in student_data.items():
        setattr(db_student, key, value)
    
    session.add(db_student)
    session.commit()
    session.refresh(db_student)
    return db_student

@router.delete("/{student_id}")
def delete_student(student_id: int, session: Session = Depends(get_session)):
    student = session.get(Student, student_id)
    if not student:
        raise HTTPException(status_code=404, detail="Student not found")
    session.delete(student)
    session.commit()
    return {"message": "Student deleted successfully"}

# --- 2. اسٹوڈنٹ حاضری (Attendance) ---

@router.post("/attendance/")
def mark_attendance(attendance_data: Attendance, session: Session = Depends(get_session)):
    if isinstance(attendance_data.attendance_date, str):
        attendance_data.attendance_date = datetime.strptime(attendance_data.attendance_date, "%Y-%m-%d").date()
    
    session.add(attendance_data)
    session.commit()
    return attendance_data

# --- 3. اسٹوڈنٹ فیس (Fees) ---

@router.post("/fees/")
def collect_fee(fee_data: Fee, session: Session = Depends(get_session)):
    if isinstance(fee_data.payment_date, str):
        fee_data.payment_date = datetime.strptime(fee_data.payment_date, "%Y-%m-%d").date()
    
    session.add(fee_data)
    session.commit()
    return fee_data

# --- 4. اسٹوڈنٹ امتحانات (Exams) ---

@router.post("/exams/")
def add_exam_result(data: Exam, session: Session = Depends(get_session)):
    if isinstance(data.exam_date, str):
        data.exam_date = datetime.strptime(data.exam_date, "%Y-%m-%d").date()
    
    session.add(data)
    session.commit()
    return data