from sqlmodel import SQLModel, Field , Relationship
from typing import Optional ,List
from datetime import date as python_date
from pydantic import field_validator




class Admin(SQLModel, table=True):
    id: Optional[int] = Field(default=None, primary_key=True)
    username: str = Field(unique=True, index=True) # یوزر نیم منفرد ہونا چاہیے
    hashed_password: str # یہاں ہم اصلی پاسورڈ نہیں بلکہ اس کا ہیش سیو کریں گے

class Student(SQLModel, table=True):
    # یہاں default=None رکھنا لازمی ہے
    id: int | None = Field(default=None, primary_key=True)
    name: str
    father_name: str
    age: int
    class_name: str

    attendances: List["Attendance"] = Relationship(back_populates="student")
    fees: List["Fee"] = Relationship(back_populates="student")
    exams: List["Exam"] = Relationship(back_populates="student")

class Attendance(SQLModel, table=True):
    id: int | None = Field(default=None, primary_key=True)
    student_id: int = Field(foreign_key="student.id")
    attendance_date: python_date = Field(index=True)
    is_present: bool = Field(default=True)

    student: Optional[Student] = Relationship(back_populates="attendances")

   

class Fee(SQLModel, table=True):
    id: int | None = Field(default=None, primary_key=True)
    student_id: int = Field(foreign_key="student.id")
    amount: int
    month: str  # مثال کے طور پر: "February 2026"
    payment_date: python_date = Field(default_factory=python_date.today)
    is_paid: bool = Field(default=True)

    student: Optional[Student] = Relationship(back_populates="fees")

# teacher records
class Teacher(SQLModel, table=True):
    id: Optional[int] = Field(default=None, primary_key=True)
    name: str
    father_name: str
    qualification: str  
    salary: int
    phone_number: str
    joining_date: python_date = Field(default_factory=python_date.today)

    attendances: List["TeacherAttendance"] = Relationship(back_populates="teacher")
    # relationship with salary
    salaries: List["Salary"] = Relationship(back_populates="teacher")

    
class TeacherAttendance(SQLModel, table=True):
    id: Optional[int] = Field(default=None, primary_key=True)
    teacher_id: int = Field(foreign_key="teacher.id")
    attendance_date: python_date
    is_present: bool = Field(default=True)
 
    remarks: Optional[str] = None 
    teacher: Optional["Teacher"] = Relationship(back_populates="attendances")


class Salary(SQLModel, table=True):
    id: Optional[int] = Field(default=None, primary_key=True)
    teacher_id: int = Field(foreign_key="teacher.id")
    amount_paid: int
    month: str 
    payment_date: python_date = Field(default_factory=python_date.today)
    payment_method: str = Field(default="Cash") 
    # relationship with teacher 
    teacher: Optional["Teacher"] = Relationship(back_populates="salaries")

# JUST FOR TOTALL MARKS NOT FOR INDIVIDUAL MARKS
class Exam(SQLModel, table=True):
    id: Optional[int] = Field(default=None, primary_key=True)
    student_id: int = Field(foreign_key="student.id")
    subject: str  # جیسے: قرآن، تجوید، فقہ، اردو
    exam_type: str  # جیسے: ماہانہ ٹیسٹ، ششماہی، سالانہ
    total_marks: int = Field(default=100)
    obtained_marks: int
    exam_date: python_date = Field(default_factory=python_date.today)

    # relationship with student 
    student: Optional["Student"] = Relationship(back_populates="exams")



