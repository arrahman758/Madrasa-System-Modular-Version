from fastapi import APIRouter, Depends, HTTPException, status
from sqlmodel import Session, select
from typing import List
from datetime import datetime

# پروجیکٹ کی دیگر فائلوں سے امپورٹ
from ..database import get_session
from ..models import Teacher, TeacherAttendance, Salary
from ..auth import oauth2_scheme

router = APIRouter(
    prefix="/teachers",
    tags=["Teachers"],
    dependencies=[Depends(oauth2_scheme)] # یہ پورا سیکشن اب محفوظ ہے
)

# --- 1. ٹیچر کے بنیادی روٹس (CRUD) ---

@router.post("/", response_model=Teacher)
def add_teacher(teacher: Teacher, session: Session = Depends(get_session)):
    # تاریخ کی تبدیلی اگر اسٹرنگ ہو
    if isinstance(teacher.joining_date, str):
        teacher.joining_date = datetime.strptime(teacher.joining_date, "%Y-%m-%d").date()
    
    session.add(teacher)
    session.commit()
    session.refresh(teacher)
    return teacher

@router.get("/", response_model=List[Teacher])
def get_all_teachers(session: Session = Depends(get_session)):
    return session.exec(select(Teacher)).all()

@router.get("/{teacher_id}")
def get_teacher_details(teacher_id: int, session: Session = Depends(get_session)):
    teacher = session.get(Teacher, teacher_id)
    if not teacher:
        raise HTTPException(status_code=404, detail="Teacher not found")
    return {
        "teacher": teacher,
        "attendance_history": teacher.attendance_records,
        "salary_history": teacher.salaries
    }

@router.put("/{teacher_id}", response_model=Teacher)
def update_teacher(teacher_id: int, updated_data: Teacher, session: Session = Depends(get_session)):
    db_teacher = session.get(Teacher, teacher_id)
    if not db_teacher:
        raise HTTPException(status_code=404, detail="Teacher not found")
    
    teacher_data = updated_data.model_dump(exclude_unset=True)
    for key, value in teacher_data.items():
        setattr(db_teacher, key, value)
    
    session.add(db_teacher)
    session.commit()
    session.refresh(db_teacher)
    return db_teacher

@router.delete("/{teacher_id}")
def delete_teacher(teacher_id: int, session: Session = Depends(get_session)):
    teacher = session.get(Teacher, teacher_id)
    if not teacher:
        raise HTTPException(status_code=404, detail="Teacher not found")
    session.delete(teacher)
    session.commit()
    return {"message": "Teacher record deleted successfully"}

# --- 2. ٹیچر کی حاضری (Teacher Attendance) ---

@router.post("/attendance/")
def mark_teacher_attendance(attendance_data: TeacherAttendance, session: Session = Depends(get_session)):
    if isinstance(attendance_data.attendance_date, str):
        attendance_data.attendance_date = datetime.strptime(attendance_data.attendance_date, "%Y-%m-%d").date()
    
    session.add(attendance_data)
    session.commit()
    return attendance_data

# --- 3. ٹیچر کی تنخواہ (Salaries) ---

@router.post("/salaries/")
def pay_salary(salary_data: Salary, session: Session = Depends(get_session)):
    if isinstance(salary_data.payment_date, str):
        salary_data.payment_date = datetime.strptime(salary_data.payment_date, "%Y-%m-%d").date()
    
    session.add(salary_data)
    session.commit()
    session.refresh(salary_data)
    return salary_data

@router.get("/salaries/all")
def get_all_salaries(session: Session = Depends(get_session)):
    return session.exec(select(Salary)).all()