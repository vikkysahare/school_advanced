import os
import sqlite3
from fastapi import FastAPI, Form, Request, Depends
from fastapi.responses import HTMLResponse, RedirectResponse
from fastapi.templating import Jinja2Templates
from fastapi.staticfiles import StaticFiles

app = FastAPI()

# Frontend templates configuration
templates = Jinja2Templates(directory="templates")

# --- DATABASE SETUP ---
DB_FILE = "database.db"

def init_db():
    conn = sqlite3.connect(DB_FILE)
    cursor = conn.cursor()
    
    # 1. Login Table
    cursor.execute('''
        CREATE TABLE IF NOT EXISTS Login (
            username TEXT PRIMARY KEY,
            password TEXT
        )
    ''')
    
    # 2. Student Table
    cursor.execute('''
        CREATE TABLE IF NOT EXISTS Student (
            Student_ID INTEGER PRIMARY KEY AUTOINCREMENT,
            Student_Name TEXT,
            Roll_Number INTEGER,
            Address TEXT,
            Contact_Number TEXT,
            Course TEXT
        )
    ''')
    
    # 3. Attendance Table
    cursor.execute('''
        CREATE TABLE IF NOT EXISTS Attendance (
            Attendance_ID INTEGER PRIMARY KEY AUTOINCREMENT,
            Student_ID INTEGER,
            Date TEXT,
            Status TEXT,
            FOREIGN KEY(Student_ID) REFERENCES Student(Student_ID)
        )
    ''')
    
    # 4. Marks Table
    cursor.execute('''
        CREATE TABLE IF NOT EXISTS Marks (
            Marks_ID INTEGER PRIMARY KEY AUTOINCREMENT,
            Student_ID INTEGER,
            Subject TEXT,
            Marks INTEGER,
            FOREIGN KEY(Student_ID) REFERENCES Student(Student_ID)
        )
    ''')
    
    # 5. Fees Table
    cursor.execute('''
        CREATE TABLE IF NOT EXISTS Fees (
            Fee_ID INTEGER PRIMARY KEY AUTOINCREMENT,
            Student_ID INTEGER,
            Fee_Amount REAL,
            Payment_Status TEXT,
            FOREIGN KEY(Student_ID) REFERENCES Student(Student_ID)
        )
    ''')
    
    # Default Admin Admin Account insert karna report ke hisab se (username: admin, password: 1234)
    cursor.execute("INSERT OR IGNORE INTO Login (username, password) VALUES ('admin', '1234')")
    
    conn.commit()
    conn.close()

init_db()

def get_db():
    conn = sqlite3.connect(DB_FILE)
    conn.row_factory = sqlite3.Row
    try:
        yield conn
    finally:
        conn.close()

# --- ROUTES & MODULE IMPLEMENTATION ---

# 1. Login Module Routes
@app.get("/", response_class=HTMLResponse)
def login_page(request: Request):
    return templates.TemplateResponse(request, "login.html", {"error": None})

@app.post("/login")
def login(username: str = Form(...), password: str = Form(...)):
    conn = sqlite3.connect(DB_FILE)
    cursor = conn.cursor()
    cursor.execute("SELECT * FROM Login WHERE username=? AND password=?", (username, password))
    user = cursor.fetchone()
    conn.close()
    
    if user:
        return RedirectResponse(url="/dashboard", status_code=303)
    else:
        return RedirectResponse(url="/?error=Invalid Credentials", status_code=303)

@app.get("/dashboard", response_class=HTMLResponse)
def dashboard(request: Request):
    return templates.TemplateResponse(request, "dashboard.html")

# 2. Student Module Routes (CRUD)
@app.get("/student", response_class=HTMLResponse)
def student_module(request: Request, db: sqlite3.Connection = Depends(get_db)):
    cursor = db.cursor()
    cursor.execute("SELECT * FROM Student")
    students = cursor.fetchall()
    return templates.TemplateResponse(request, "student.html", {"students": students})

@app.post("/student/add")
def add_student(name: str = Form(...), roll: int = Form(...), address: str = Form(...), contact: str = Form(...), course: str = Form(...), db: sqlite3.Connection = Depends(get_db)):
    cursor = db.cursor()
    cursor.execute("INSERT INTO Student (Student_Name, Roll_Number, Address, Contact_Number, Course) VALUES (?, ?, ?, ?, ?)", (name, roll, address, contact, course))
    db.commit()
    return RedirectResponse(url="/student", status_code=303)

@app.get("/student/delete/{student_id}")
def delete_student(student_id: int, db: sqlite3.Connection = Depends(get_db)):
    cursor = db.cursor()
    cursor.execute("DELETE FROM Student WHERE Student_ID=?", (student_id,))
    db.commit()
    return RedirectResponse(url="/student", status_code=303)

# 3. Attendance Module Routes
@app.get("/attendance", response_class=HTMLResponse)
def attendance_module(request: Request, db: sqlite3.Connection = Depends(get_db)):
    cursor = db.cursor()
    cursor.execute("SELECT * FROM Student")
    students = cursor.fetchall()
    cursor.execute("SELECT Attendance.*, Student.Student_Name FROM Attendance JOIN Student ON Attendance.Student_ID = Student.Student_ID")
    records = cursor.fetchall()
    return templates.TemplateResponse(request, "attendance.html", {"students": students, "records": records})

@app.post("/attendance/add")
def add_attendance(student_id: int = Form(...), date: str = Form(...), status: str = Form(...), db: sqlite3.Connection = Depends(get_db)):
    cursor = db.cursor()
    cursor.execute("INSERT INTO Attendance (Student_ID, Date, Status) VALUES (?, ?, ?)", (student_id, date, status))
    db.commit()
    return RedirectResponse(url="/attendance", status_code=303)

# 4. Marks Module Routes
@app.get("/marks", response_class=HTMLResponse)
def marks_module(request: Request, db: sqlite3.Connection = Depends(get_db)):
    cursor = db.cursor()
    cursor.execute("SELECT * FROM Student")
    students = cursor.fetchall()
    cursor.execute("SELECT Marks.*, Student.Student_Name FROM Marks JOIN Student ON Marks.Student_ID = Student.Student_ID")
    records = cursor.fetchall()
    return templates.TemplateResponse(request, "marks.html", {"students": students, "records": records})

@app.post("/marks/add")
def add_marks(student_id: int = Form(...), subject: str = Form(...), marks: int = Form(...), db: sqlite3.Connection = Depends(get_db)):
    cursor = db.cursor()
    cursor.execute("INSERT INTO Marks (Student_ID, Subject, Marks) VALUES (?, ?, ?)", (student_id, subject, marks))
    db.commit()
    return RedirectResponse(url="/marks", status_code=303)

# 5. Fee Module Routes
@app.get("/fees", response_class=HTMLResponse)
def fees_module(request: Request, db: sqlite3.Connection = Depends(get_db)):
    cursor = db.cursor()
    cursor.execute("SELECT * FROM Student")
    students = cursor.fetchall()
    cursor.execute("SELECT Fees.*, Student.Student_Name FROM Fees JOIN Student ON Fees.Student_ID = Student.Student_ID")
    records = cursor.fetchall()
    return templates.TemplateResponse(request, "fees.html", {"students": students, "records": records})

@app.post("/fees/add")
def add_fees(student_id: int = Form(...), amount: float = Form(...), status: str = Form(...), db: sqlite3.Connection = Depends(get_db)):
    cursor = db.cursor()
    cursor.execute("INSERT INTO Fees (Student_ID, Fee_Amount, Payment_Status) VALUES (?, ?, ?)", (student_id, amount, status))
    db.commit()
    return RedirectResponse(url="/fees", status_code=303)
# 6. Comprehensive Report Module Route
@app.get("/reports", response_class=HTMLResponse)
def reports_module(request: Request, db: sqlite3.Connection = Depends(get_db)):
    cursor = db.cursor()
    
    # A. Student Stats
    cursor.execute("SELECT COUNT(*) FROM Student")
    total_students = cursor.fetchone()[0]
    
    # B. Attendance Stats
    cursor.execute("SELECT COUNT(*) FROM Attendance WHERE Status='Present'")
    total_presents = cursor.fetchone()[0]
    cursor.execute("SELECT COUNT(*) FROM Attendance")
    total_attendance_logs = cursor.fetchone()[0]
    attendance_percentage = round((total_presents / total_attendance_logs * 100), 2) if total_attendance_logs > 0 else 0
    
    # C. Marks Stats (Average Performance)
    cursor.execute("SELECT AVG(Marks) FROM Marks")
    avg_marks = cursor.fetchone()[0]
    avg_marks = round(avg_marks, 2) if avg_marks else 0
    
    # D. Financial/Fees Stats
    cursor.execute("SELECT SUM(Fee_Amount) FROM Fees WHERE Payment_Status='Paid'")
    total_collected = cursor.fetchone()[0]
    total_collected = total_collected if total_collected else 0
    
    cursor.execute("SELECT SUM(Fee_Amount) FROM Fees WHERE Payment_Status='Pending'")
    total_pending = cursor.fetchone()[0]
    total_pending = total_pending if total_pending else 0

    # Live Detailed Lists for Detailed Reports
    cursor.execute("SELECT Student_Name, Course FROM Student")
    student_list = cursor.fetchall()
    
    cursor.execute("""
        SELECT Student.Student_Name, COUNT(Attendance.Attendance_ID) as TotalDays,
        SUM(CASE WHEN Attendance.Status = 'Present' THEN 1 ELSE 0 END) as PresentDays
        FROM Student LEFT JOIN Attendance ON Student.Student_ID = Attendance.Student_ID
        GROUP BY Student.Student_ID
    """)
    attendance_report = cursor.fetchall()

    cursor.execute("""
        SELECT Student.Student_Name, AVG(Marks.Marks) as AvgScore 
        FROM Student JOIN Marks ON Student.Student_ID = Marks.Student_ID 
        GROUP BY Student.Student_ID
    """)
    academic_report = cursor.fetchall()

    cursor.execute("""
        SELECT Student.Student_Name, SUM(Fees.Fee_Amount) as TotalAmount, Fees.Payment_Status 
        FROM Student JOIN Fees ON Student.Student_ID = Fees.Student_ID 
        GROUP BY Student.Student_ID
    """)
    financial_report = cursor.fetchall()

    context = {
        "total_students": total_students,
        "attendance_percentage": attendance_percentage,
        "avg_marks": avg_marks,
        "total_collected": total_collected,
        "total_pending": total_pending,
        "student_list": student_list,
        "attendance_report": attendance_report,
        "academic_report": academic_report,
        "financial_report": financial_report
    }
    
    return templates.TemplateResponse(request, "reports.html", context)
if __name__ == "__main__":
    import uvicorn
    # Azure environment variable se port uthayega, nahi toh default 8000 use karega
    port = int(os.environ.get("PORT", 8000))
    uvicorn.run("main:app", host="0.0.0.0", port=port)