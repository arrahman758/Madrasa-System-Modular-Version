from fastapi.staticfiles import StaticFiles

from fastapi import FastAPI
from .database import create_db_and_tables
# تمام راؤٹرز کو امپورٹ کریں
from .routers import auth_router, student_router, teacher_router, report_router

# FastAPI ایپ کا آغاز
app = FastAPI(
    title="Madrasa Management System",
    description="A modular API for managing Madrasa Students and Teachers",
    version="2.0.0"
)

# سرور شروع ہوتے ہی ڈیٹا بیس ٹیبلز بنانا
@app.on_event("startup")
def on_startup():
    create_db_and_tables()



# 1. Authentication (Login/Register)
app.include_router(auth_router)

# 2. Students (Management, Attendance, Fees, Exams)
app.include_router(student_router)


# 3. Teachers (Management, Salaries)
app.include_router(teacher_router)

# 4. Reports (Summary for Students)
app.include_router(report_router)

app.mount("/static", StaticFiles(directory="static"), name="static")

  
@app.get("/")
def home():
    return {
        "message": "Welcome to Madrasa API v2.0",
        "status": "Running",
        "documentation": "/docs"
    }