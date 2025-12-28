from fastapi.responses import HTMLResponse
from fastapi import FastAPI, Depends
from sqlalchemy.orm import Session
from sqlalchemy import func
from pydantic import BaseModel

from dotenv import load_dotenv
load_dotenv()
from .db import Base, engine, get_db
from .models import Student, Course



# tabloları otomatik oluştur
Base.metadata.create_all(bind=engine)

app = FastAPI(title="Education API")

# ---------- SCHEMA (Swagger için) ----------
class StudentCreate(BaseModel):
    full_name: str

class CourseCreate(BaseModel):
    name: str


# ---------- TEST ----------
@app.get("/health")
def health():
    return {"status": "ok"}


# ---------- STUDENT ----------
@app.post("/students")
def create_student(student: StudentCreate, db: Session = Depends(get_db)):
    new_student = Student(full_name=student.full_name)
    db.add(new_student)
    db.commit()
    db.refresh(new_student)
    return new_student


@app.get("/students")
def get_students(db: Session = Depends(get_db)):
    return db.query(Student).all()


# ---------- COURSE ----------
@app.post("/courses")
def create_course(course: CourseCreate, db: Session = Depends(get_db)):
    new_course = Course(name=course.name)
    db.add(new_course)
    db.commit()
    db.refresh(new_course)
    return new_course


@app.get("/courses")
def get_courses(db: Session = Depends(get_db)):
    return db.query(Course).all()


# ---------- STATS ----------
@app.get("/stats")
def stats(db: Session = Depends(get_db)):
    student_count = db.query(func.count(Student.id)).scalar()
    course_count = db.query(func.count(Course.id)).scalar()
    return {
        "total_students": student_count,
        "total_courses": course_count
    }

@app.get("/", response_class=HTMLResponse)
def home():
    return """
    <!DOCTYPE html>
    <html>
    <head>
        <title>Education API</title>
        <style>
            body {
                font-family: Arial, sans-serif;
                background-color: #f4f6f8;
                display: flex;
                justify-content: center;
                align-items: center;
                height: 100vh;
            }
            .card {
                background: white;
                padding: 40px;
                border-radius: 10px;
                box-shadow: 0 4px 10px rgba(0,0,0,0.1);
                text-align: center;
            }
            a {
                display: inline-block;
                margin-top: 20px;
                padding: 12px 20px;
                background-color: #0d6efd;
                color: white;
                text-decoration: none;
                border-radius: 5px;
                font-weight: bold;
            }
        </style>
    </head>
    <body>
        <div class="card">
            <h1>Education API</h1>
            <p>Uygulama başarıyla çalışıyor ✅</p>
            <a href="/docs">Swagger API Dokümantasyonu</a>
        </div>
    </body>
    </html>
    """
