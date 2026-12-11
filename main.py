
from fastapi import FastAPI, Request, Form
from fastapi.templating import Jinja2Templates
from fastapi.staticfiles import StaticFiles
from fastapi.responses import RedirectResponse

from database import engine, SessionLocal, Base
from models import Student


app = FastAPI()

# Create database tables
Base.metadata.create_all(bind=engine)


# Templates Configuration
templates = Jinja2Templates(directory="templates")


# Static Files Configuration
#app.mount(
#    "/static",
#    StaticFiles(directory="static"),
#    name="static"
#)


# DASHBOARD
@app.get("/dashboard")
async def dashboard(request: Request):

    db = SessionLocal()

    try:
        total_students = db.query(Student).count()

        return templates.TemplateResponse(
            request=request,
            name="dashboard.html",
            context={
                "title": "SMS Dashboard",
                "total_students": total_students
            }
        )

    finally:
        db.close()


# READ: Display All Students
@app.get("/")
async def get_students(request: Request):

    db = SessionLocal()

    try:
        students = db.query(Student).all()

        return templates.TemplateResponse(
            request=request,
            name="students/list.html",
            context={
                "students": students,
                "title": "Students List"
            }
        )

    finally:
        db.close()


# CREATE: Display Add Student Form
@app.get("/students/add")
async def add_student_page(request: Request):

    return templates.TemplateResponse(
        request=request,
        name="students/add.html",
        context={
            "title": "Add Student"
        }
    )


# CREATE: Save Student
@app.post("/students/add")
async def create_student(
    name: str = Form(...),
    email: str = Form(...),
    age: int = Form(...),
    course: str = Form(...)
):

    db = SessionLocal()

    try:
        student = Student(
            name=name,
            email=email,
            age=age,
            course=course
        )

        db.add(student)
        db.commit()

        return RedirectResponse(
            url="/",
            status_code=303
        )

    finally:
        db.close()


# UPDATE: Display Edit Student Form
@app.get("/students/edit/{student_id}")
async def edit_student_page(
    request: Request,
    student_id: int
):

    db = SessionLocal()

    try:
        student = db.query(Student).filter(
            Student.id == student_id
        ).first()

        if not student:
            return RedirectResponse(
                url="/",
                status_code=303
            )

        return templates.TemplateResponse(
            request=request,
            name="students/edit.html",
            context={
                "student": student,
                "title": "Edit Student"
            }
        )

    finally:
        db.close()


# UPDATE: Save Student Changes
@app.post("/students/edit/{student_id}")
async def update_student(
    student_id: int,
    name: str = Form(...),
    email: str = Form(...),
    age: int = Form(...),
    course: str = Form(...)
):

    db = SessionLocal()

    try:
        student = db.query(Student).filter(
            Student.id == student_id
        ).first()

        if not student:
            return RedirectResponse(
                url="/",
                status_code=303
            )

        student.name = name
        student.email = email
        student.age = age
        student.course = course

        db.commit()

        return RedirectResponse(
            url="/",
            status_code=303
        )

    finally:
        db.close()


# DELETE: Remove Student
@app.post("/students/delete/{student_id}")
async def delete_student(student_id: int):

    db = SessionLocal()

    try:
        student = db.query(Student).filter(
            Student.id == student_id
        ).first()

        if student:
            db.delete(student)
            db.commit()

        return RedirectResponse(
            url="/",
            status_code=303
        )

    finally:
        db.close()
