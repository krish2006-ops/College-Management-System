
import sqlite3
from datetime import date
from fastapi import FastAPI, HTTPException
from fastapi.middleware.cors import CORSMiddleware
from pydantic import BaseModel, EmailStr, Field

from database import get_db_connection


app = FastAPI(
    title="College Management System API",
    description="Complete backend for college operations",
    version="3.0.0"
)

app.add_middleware(
    CORSMiddleware,
    allow_origins=["http://localhost:5173"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)


# =====================================
# DATABASE SETUP
# =====================================

@app.get("/")
def home():
    return {
        "message": "College Management System Backend is running!",
        "status": "Success",
        "version": "3.0.0"
    }


@app.get("/api/health")
def health_check():
    return {"status": "healthy"}


@app.get("/api/setup-database")
def setup_database():
    connection = get_db_connection()

    try:
        connection.executescript("""
            CREATE TABLE IF NOT EXISTS students (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                student_id TEXT UNIQUE NOT NULL,
                name TEXT NOT NULL,
                email TEXT UNIQUE NOT NULL,
                course TEXT NOT NULL,
                created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
            );

            CREATE TABLE IF NOT EXISTS faculty (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                faculty_id TEXT UNIQUE NOT NULL,
                name TEXT NOT NULL,
                email TEXT UNIQUE NOT NULL,
                department TEXT NOT NULL,
                designation TEXT NOT NULL,
                phone TEXT NOT NULL,
                created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
            );

            CREATE TABLE IF NOT EXISTS courses (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                course_code TEXT UNIQUE NOT NULL,
                course_name TEXT NOT NULL,
                department TEXT NOT NULL,
                duration TEXT NOT NULL,
                description TEXT DEFAULT '',
                created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
            );

            CREATE TABLE IF NOT EXISTS departments (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                department_code TEXT UNIQUE NOT NULL,
                department_name TEXT NOT NULL,
                head_of_department TEXT NOT NULL,
                description TEXT DEFAULT '',
                created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
            );

            CREATE TABLE IF NOT EXISTS attendance (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                student_id TEXT NOT NULL,
                attendance_date TEXT NOT NULL,
                status TEXT NOT NULL CHECK(status IN ('Present', 'Absent', 'Late')),
                created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
                UNIQUE(student_id, attendance_date)
            );

            CREATE TABLE IF NOT EXISTS examinations (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                exam_code TEXT UNIQUE NOT NULL,
                exam_name TEXT NOT NULL,
                course TEXT NOT NULL,
                exam_date TEXT NOT NULL,
                total_marks REAL NOT NULL,
                created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
            );

            CREATE TABLE IF NOT EXISTS exam_results (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                exam_code TEXT NOT NULL,
                student_id TEXT NOT NULL,
                marks_obtained REAL NOT NULL,
                percentage REAL NOT NULL,
                grade TEXT NOT NULL,
                created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
                UNIQUE(exam_code, student_id)
            );
        """)

        connection.commit()

        return {
            "message": "All seven management tables are ready!",
            "status": "Success"
        }

    finally:
        connection.close()


# =====================================
# STUDENT MANAGEMENT
# =====================================

class StudentCreate(BaseModel):
    student_id: str
    name: str
    email: EmailStr
    course: str


class StudentUpdate(BaseModel):
    name: str
    email: EmailStr
    course: str


@app.get("/api/students")
def get_students():
    connection = get_db_connection()
    try:
        rows = connection.execute(
            "SELECT * FROM students ORDER BY id DESC"
        ).fetchall()
        return [dict(row) for row in rows]
    finally:
        connection.close()


@app.post("/api/students")
def create_student(student: StudentCreate):
    connection = get_db_connection()
    try:
        connection.execute(
            """INSERT INTO students
            (student_id, name, email, course)
            VALUES (?, ?, ?, ?)""",
            (student.student_id, student.name,
             str(student.email), student.course)
        )
        connection.commit()
        return {"message": "Student registered successfully!",
                "student_id": student.student_id}
    except sqlite3.IntegrityError:
        raise HTTPException(409, "Student ID or email already exists")
    finally:
        connection.close()


@app.put("/api/students/{student_id}")
def update_student(student_id: str, student: StudentUpdate):
    connection = get_db_connection()
    try:
        cursor = connection.execute(
            """UPDATE students SET name=?, email=?, course=?
            WHERE student_id=?""",
            (student.name, str(student.email), student.course, student_id)
        )
        connection.commit()
        if cursor.rowcount == 0:
            raise HTTPException(404, "Student not found")
        return {"message": "Student updated successfully!"}
    except sqlite3.IntegrityError:
        raise HTTPException(409, "Email already belongs to another student")
    finally:
        connection.close()


@app.delete("/api/students/{student_id}")
def delete_student(student_id: str):
    connection = get_db_connection()
    try:
        cursor = connection.execute(
            "DELETE FROM students WHERE student_id=?", (student_id,)
        )
        connection.commit()
        if cursor.rowcount == 0:
            raise HTTPException(404, "Student not found")
        return {"message": "Student deleted successfully!"}
    finally:
        connection.close()


# =====================================
# FACULTY MANAGEMENT
# =====================================

class FacultyCreate(BaseModel):
    faculty_id: str
    name: str
    email: EmailStr
    department: str
    designation: str
    phone: str


class FacultyUpdate(BaseModel):
    name: str
    email: EmailStr
    department: str
    designation: str
    phone: str


@app.get("/api/faculty")
def get_faculty():
    connection = get_db_connection()
    try:
        rows = connection.execute(
            "SELECT * FROM faculty ORDER BY id DESC"
        ).fetchall()
        return [dict(row) for row in rows]
    finally:
        connection.close()


@app.post("/api/faculty")
def create_faculty(member: FacultyCreate):
    connection = get_db_connection()
    try:
        connection.execute(
            """INSERT INTO faculty
            (faculty_id, name, email, department, designation, phone)
            VALUES (?, ?, ?, ?, ?, ?)""",
            (member.faculty_id, member.name, str(member.email),
             member.department, member.designation, member.phone)
        )
        connection.commit()
        return {"message": "Faculty member added successfully!",
                "faculty_id": member.faculty_id}
    except sqlite3.IntegrityError:
        raise HTTPException(409, "Faculty ID or email already exists")
    finally:
        connection.close()


@app.put("/api/faculty/{faculty_id}")
def update_faculty(faculty_id: str, member: FacultyUpdate):
    connection = get_db_connection()
    try:
        cursor = connection.execute(
            """UPDATE faculty SET name=?, email=?, department=?,
            designation=?, phone=? WHERE faculty_id=?""",
            (member.name, str(member.email), member.department,
             member.designation, member.phone, faculty_id)
        )
        connection.commit()
        if cursor.rowcount == 0:
            raise HTTPException(404, "Faculty member not found")
        return {"message": "Faculty member updated successfully!"}
    except sqlite3.IntegrityError:
        raise HTTPException(409, "Email already belongs to another faculty member")
    finally:
        connection.close()


@app.delete("/api/faculty/{faculty_id}")
def delete_faculty(faculty_id: str):
    connection = get_db_connection()
    try:
        cursor = connection.execute(
            "DELETE FROM faculty WHERE faculty_id=?", (faculty_id,)
        )
        connection.commit()
        if cursor.rowcount == 0:
            raise HTTPException(404, "Faculty member not found")
        return {"message": "Faculty member deleted successfully!"}
    finally:
        connection.close()


# =====================================
# COURSE MANAGEMENT
# =====================================

class CourseCreate(BaseModel):
    course_code: str
    course_name: str
    department: str
    duration: str
    description: str = ""


class CourseUpdate(BaseModel):
    course_name: str
    department: str
    duration: str
    description: str = ""


@app.get("/api/courses")
def get_courses():
    connection = get_db_connection()
    try:
        rows = connection.execute(
            "SELECT * FROM courses ORDER BY id DESC"
        ).fetchall()
        return [dict(row) for row in rows]
    finally:
        connection.close()


@app.post("/api/courses")
def create_course(course: CourseCreate):
    connection = get_db_connection()
    try:
        connection.execute(
            """INSERT INTO courses
            (course_code, course_name, department, duration, description)
            VALUES (?, ?, ?, ?, ?)""",
            (course.course_code, course.course_name, course.department,
             course.duration, course.description)
        )
        connection.commit()
        return {"message": "Course added successfully!",
                "course_code": course.course_code}
    except sqlite3.IntegrityError:
        raise HTTPException(409, "Course code already exists")
    finally:
        connection.close()


@app.put("/api/courses/{course_code}")
def update_course(course_code: str, course: CourseUpdate):
    connection = get_db_connection()
    try:
        cursor = connection.execute(
            """UPDATE courses SET course_name=?, department=?,
            duration=?, description=? WHERE course_code=?""",
            (course.course_name, course.department, course.duration,
             course.description, course_code)
        )
        connection.commit()
        if cursor.rowcount == 0:
            raise HTTPException(404, "Course not found")
        return {"message": "Course updated successfully!"}
    finally:
        connection.close()


@app.delete("/api/courses/{course_code}")
def delete_course(course_code: str):
    connection = get_db_connection()
    try:
        cursor = connection.execute(
            "DELETE FROM courses WHERE course_code=?", (course_code,)
        )
        connection.commit()
        if cursor.rowcount == 0:
            raise HTTPException(404, "Course not found")
        return {"message": "Course deleted successfully!"}
    finally:
        connection.close()


# =====================================
# DEPARTMENT MANAGEMENT
# =====================================

class DepartmentCreate(BaseModel):
    department_code: str
    department_name: str
    head_of_department: str
    description: str = ""


class DepartmentUpdate(BaseModel):
    department_name: str
    head_of_department: str
    description: str = ""


@app.get("/api/departments")
def get_departments():
    connection = get_db_connection()
    try:
        rows = connection.execute(
            "SELECT * FROM departments ORDER BY id DESC"
        ).fetchall()
        return [dict(row) for row in rows]
    finally:
        connection.close()


@app.post("/api/departments")
def create_department(department: DepartmentCreate):
    connection = get_db_connection()
    try:
        connection.execute(
            """INSERT INTO departments
            (department_code, department_name, head_of_department, description)
            VALUES (?, ?, ?, ?)""",
            (department.department_code, department.department_name,
             department.head_of_department, department.description)
        )
        connection.commit()
        return {"message": "Department added successfully!",
                "department_code": department.department_code}
    except sqlite3.IntegrityError:
        raise HTTPException(409, "Department code already exists")
    finally:
        connection.close()


@app.put("/api/departments/{department_code}")
def update_department(department_code: str, department: DepartmentUpdate):
    connection = get_db_connection()
    try:
        cursor = connection.execute(
            """UPDATE departments SET department_name=?,
            head_of_department=?, description=? WHERE department_code=?""",
            (department.department_name, department.head_of_department,
             department.description, department_code)
        )
        connection.commit()
        if cursor.rowcount == 0:
            raise HTTPException(404, "Department not found")
        return {"message": "Department updated successfully!"}
    finally:
        connection.close()


@app.delete("/api/departments/{department_code}")
def delete_department(department_code: str):
    connection = get_db_connection()
    try:
        cursor = connection.execute(
            "DELETE FROM departments WHERE department_code=?",
            (department_code,)
        )
        connection.commit()
        if cursor.rowcount == 0:
            raise HTTPException(404, "Department not found")
        return {"message": "Department deleted successfully!"}
    finally:
        connection.close()


# =====================================
# ATTENDANCE MANAGEMENT
# =====================================

class AttendanceCreate(BaseModel):
    student_id: str
    attendance_date: date
    status: str


class AttendanceUpdate(BaseModel):
    attendance_date: date
    status: str


def validate_attendance_status(status):
    if status not in ["Present", "Absent", "Late"]:
        raise HTTPException(
            400, "Status must be Present, Absent or Late"
        )


@app.get("/api/attendance")
def get_attendance():
    connection = get_db_connection()
    try:
        rows = connection.execute(
            """SELECT a.*, s.name AS student_name
            FROM attendance a
            LEFT JOIN students s ON a.student_id=s.student_id
            ORDER BY a.attendance_date DESC, a.id DESC"""
        ).fetchall()
        return [dict(row) for row in rows]
    finally:
        connection.close()


@app.post("/api/attendance")
def create_attendance(record: AttendanceCreate):
    validate_attendance_status(record.status)
    connection = get_db_connection()
    try:
        student = connection.execute(
            "SELECT student_id FROM students WHERE student_id=?",
            (record.student_id,)
        ).fetchone()

        if not student:
            raise HTTPException(404, "Student not found")

        connection.execute(
            """INSERT INTO attendance
            (student_id, attendance_date, status) VALUES (?, ?, ?)""",
            (record.student_id, record.attendance_date.isoformat(),
             record.status)
        )
        connection.commit()
        return {"message": "Attendance recorded successfully!"}
    except sqlite3.IntegrityError:
        raise HTTPException(409, "Attendance already exists for this student and date")
    finally:
        connection.close()


@app.put("/api/attendance/{attendance_id}")
def update_attendance(attendance_id: int, record: AttendanceUpdate):
    validate_attendance_status(record.status)
    connection = get_db_connection()
    try:
        cursor = connection.execute(
            """UPDATE attendance SET attendance_date=?, status=?
            WHERE id=?""",
            (record.attendance_date.isoformat(), record.status, attendance_id)
        )
        connection.commit()
        if cursor.rowcount == 0:
            raise HTTPException(404, "Attendance record not found")
        return {"message": "Attendance updated successfully!"}
    finally:
        connection.close()


@app.delete("/api/attendance/{attendance_id}")
def delete_attendance(attendance_id: int):
    connection = get_db_connection()
    try:
        cursor = connection.execute(
            "DELETE FROM attendance WHERE id=?", (attendance_id,)
        )
        connection.commit()
        if cursor.rowcount == 0:
            raise HTTPException(404, "Attendance record not found")
        return {"message": "Attendance deleted successfully!"}
    finally:
        connection.close()


# =====================================
# EXAMINATION MANAGEMENT
# =====================================

class ExamCreate(BaseModel):
    exam_code: str
    exam_name: str
    course: str
    exam_date: date
    total_marks: float = Field(gt=0)


class ExamUpdate(BaseModel):
    exam_name: str
    course: str
    exam_date: date
    total_marks: float = Field(gt=0)


@app.get("/api/examinations")
def get_examinations():
    connection = get_db_connection()
    try:
        rows = connection.execute(
            "SELECT * FROM examinations ORDER BY exam_date DESC"
        ).fetchall()
        return [dict(row) for row in rows]
    finally:
        connection.close()


@app.post("/api/examinations")
def create_examination(exam: ExamCreate):
    connection = get_db_connection()
    try:
        connection.execute(
            """INSERT INTO examinations
            (exam_code, exam_name, course, exam_date, total_marks)
            VALUES (?, ?, ?, ?, ?)""",
            (exam.exam_code, exam.exam_name, exam.course,
             exam.exam_date.isoformat(), exam.total_marks)
        )
        connection.commit()
        return {"message": "Examination created successfully!"}
    except sqlite3.IntegrityError:
        raise HTTPException(409, "Examination code already exists")
    finally:
        connection.close()


@app.put("/api/examinations/{exam_code}")
def update_examination(exam_code: str, exam: ExamUpdate):
    connection = get_db_connection()
    try:
        cursor = connection.execute(
            """UPDATE examinations SET exam_name=?, course=?,
            exam_date=?, total_marks=? WHERE exam_code=?""",
            (exam.exam_name, exam.course, exam.exam_date.isoformat(),
             exam.total_marks, exam_code)
        )
        connection.commit()
        if cursor.rowcount == 0:
            raise HTTPException(404, "Examination not found")
        return {"message": "Examination updated successfully!"}
    finally:
        connection.close()


@app.delete("/api/examinations/{exam_code}")
def delete_examination(exam_code: str):
    connection = get_db_connection()
    try:
        connection.execute(
            "DELETE FROM exam_results WHERE exam_code=?", (exam_code,)
        )
        cursor = connection.execute(
            "DELETE FROM examinations WHERE exam_code=?", (exam_code,)
        )
        connection.commit()
        if cursor.rowcount == 0:
            raise HTTPException(404, "Examination not found")
        return {"message": "Examination and its results deleted successfully!"}
    finally:
        connection.close()


# =====================================
# EXAMINATION RESULTS
# =====================================

class ResultCreate(BaseModel):
    exam_code: str
    student_id: str
    marks_obtained: float = Field(ge=0)


class ResultUpdate(BaseModel):
    marks_obtained: float = Field(ge=0)


def calculate_grade(percentage):
    if percentage >= 90:
        return "A+"
    if percentage >= 80:
        return "A"
    if percentage >= 70:
        return "B"
    if percentage >= 60:
        return "C"
    if percentage >= 50:
        return "D"
    if percentage >= 40:
        return "E"
    return "F"


@app.get("/api/results")
def get_results():
    connection = get_db_connection()
    try:
        rows = connection.execute(
            """SELECT r.*, s.name AS student_name,
            e.exam_name, e.total_marks
            FROM exam_results r
            LEFT JOIN students s ON r.student_id=s.student_id
            LEFT JOIN examinations e ON r.exam_code=e.exam_code
            ORDER BY r.id DESC"""
        ).fetchall()
        return [dict(row) for row in rows]
    finally:
        connection.close()


@app.post("/api/results")
def create_result(result: ResultCreate):
    connection = get_db_connection()
    try:
        exam = connection.execute(
            "SELECT total_marks FROM examinations WHERE exam_code=?",
            (result.exam_code,)
        ).fetchone()

        if not exam:
            raise HTTPException(404, "Examination not found")

        student = connection.execute(
            "SELECT student_id FROM students WHERE student_id=?",
            (result.student_id,)
        ).fetchone()

        if not student:
            raise HTTPException(404, "Student not found")

        if result.marks_obtained > exam["total_marks"]:
            raise HTTPException(400, "Marks cannot exceed total marks")

        percentage = round(
            (result.marks_obtained / exam["total_marks"]) * 100, 2
        )
        grade = calculate_grade(percentage)

        connection.execute(
            """INSERT INTO exam_results
            (exam_code, student_id, marks_obtained, percentage, grade)
            VALUES (?, ?, ?, ?, ?)""",
            (result.exam_code, result.student_id,
             result.marks_obtained, percentage, grade)
        )
        connection.commit()

        return {
            "message": "Result saved successfully!",
            "percentage": percentage,
            "grade": grade
        }
    except sqlite3.IntegrityError:
        raise HTTPException(409, "A result already exists for this student and examination")
    finally:
        connection.close()


@app.put("/api/results/{result_id}")
def update_result(result_id: int, result: ResultUpdate):
    connection = get_db_connection()
    try:
        existing = connection.execute(
            """SELECT r.exam_code, e.total_marks
            FROM exam_results r
            JOIN examinations e ON r.exam_code=e.exam_code
            WHERE r.id=?""",
            (result_id,)
        ).fetchone()

        if not existing:
            raise HTTPException(404, "Result not found")

        if result.marks_obtained > existing["total_marks"]:
            raise HTTPException(400, "Marks cannot exceed total marks")

        percentage = round(
            (result.marks_obtained / existing["total_marks"]) * 100, 2
        )
        grade = calculate_grade(percentage)

        connection.execute(
            """UPDATE exam_results
            SET marks_obtained=?, percentage=?, grade=?
            WHERE id=?""",
            (result.marks_obtained, percentage, grade, result_id)
        )
        connection.commit()

        return {
            "message": "Result updated successfully!",
            "percentage": percentage,
            "grade": grade
        }
    finally:
        connection.close()


@app.delete("/api/results/{result_id}")
def delete_result(result_id: int):
    connection = get_db_connection()
    try:
        cursor = connection.execute(
            "DELETE FROM exam_results WHERE id=?", (result_id,)
        )
        connection.commit()
        if cursor.rowcount == 0:
            raise HTTPException(404, "Result not found")
        return {"message": "Result deleted successfully!"}
    finally:
        connection.close()
