from fastapi import APIRouter, Depends
from sqlmodel import Session, select
from datetime import date

# پروجیکٹ کی دیگر فائلوں سے امپورٹ
from ..database import get_session
from ..models import Student, Attendance, Fee, Exam
from ..auth import oauth2_scheme

router = APIRouter(
    prefix="/reports",
    tags=["Reports"],
    dependencies=[Depends(oauth2_scheme)]
)

@router.get("/student-summary")
def get_student_summary(session: Session = Depends(get_session)):
    # 1. طلبہ کی کل تعداد
    total_students = len(session.exec(select(Student)).all())
    
    # 2. آج کی حاضری (صرف طلبہ)
    today = date.today()
    st_attendance_today = session.exec(select(Attendance).where(Attendance.attendance_date == today)).all()
    students_present = len([r for r in st_attendance_today if r.is_present])
    
    # 3. مالیاتی خلاصہ (کل فیس)
    total_fees_collected = sum(f.amount for f in session.exec(select(Fee)).all())
    
    # 4. تعلیمی خلاصہ (امتحانی نتائج)
    all_exam_results = session.exec(select(Exam)).all()
    total_marks_obtained = sum(e.obtained_marks for e in all_exam_results)
    total_max_marks = sum(e.total_marks for e in all_exam_results)
    
    # اوسط فیصد کا حساب
    overall_percentage = 0
    if total_max_marks > 0:
        overall_percentage = (total_marks_obtained / total_max_marks) * 100

    return {
        "report_date": today,
        "student_stats": {
            "total_registered": total_students,
            "present_today": students_present,
            "attendance_rate": f"{(students_present/total_students)*100:.2f}%" if total_students > 0 else "0%"
        },
        "financial_stats": {
            "total_fees_collected": total_fees_collected
        },
        "academic_stats": {
            "total_exams_conducted": len(all_exam_results),
            "average_score": f"{overall_percentage:.2f}%"
        }
    }