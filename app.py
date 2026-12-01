from flask import Flask, render_template, request, redirect, session, flash
import sqlite3
from datetime import datetime
import re


app = Flask(__name__)

app.secret_key = "secret_key_change_this"

# ============= UTILITY FUNCTIONS =============

def get_db_connection():
    """Get database connection"""
    conn = sqlite3.connect("database.db")
    conn.row_factory = sqlite3.Row
    return conn

def validate_email(email):
    """Validate email format"""
    pattern = r'^[a-zA-Z0-9._%+-]+@[a-zA-Z0-9.-]+\.[a-zA-Z]{2,}$'
    return re.match(pattern, email) is not None

def validate_password(password):
    """Validate password (minimum 6 characters)"""
    return len(password) >= 6



# ---------------- HOME ----------------

@app.route("/")
def home():
    return render_template("index.html")

# ============= STUDENT REGISTRATION ================

@app.route("/student_registration", methods=["GET", "POST"])
def register():
    if request.method == "POST":
        name = request.form.get("name", "").strip()
        rollno = request.form.get("rollno", "").strip()
        department = request.form.get("department", "").strip()
        year = request.form.get("year", "").strip()
        email = request.form.get("email", "").strip()
        password = request.form.get("password", "").strip()
        confirm_password = request.form.get("confirm_password", "").strip()

        # Validation
        if not all([name, rollno, department, year, email, password]):
            flash("All fields are required!", "error")
            return render_template("student_registration.html")

        if not validate_email(email):
            flash("Invalid email format!", "error")
            return render_template("student_registration.html")

        if not validate_password(password):
            flash("Password must be at least 6 characters long!", "error")
            return render_template("student_registration.html")

        if password != confirm_password:
            flash("Passwords do not match!", "error")
            return render_template("student_registration.html")

        try:
            conn = get_db_connection()
            cur = conn.cursor()

            # Check if email already exists
            cur.execute("SELECT email FROM students WHERE email=?", (email,))
            if cur.fetchone():
                flash("Email already registered!", "error")
                return render_template("student_registration.html")

            cur.execute("""
                INSERT INTO students
                (name, rollno, department, year, email, password)
                VALUES (?, ?, ?, ?, ?, ?)
            """, (name, rollno, department, year, email, password))

            conn.commit()
            conn.close()

            flash("Registration successful! Please login.", "success")
            return redirect("/student_login")
        except Exception as e:
            flash("Registration failed! Please try again.", "error")
            return render_template("student_registration.html")

    return render_template("student_registration.html")


# ============= STUDENT LOGIN ================

@app.route("/student_login", methods=["GET","POST"])
def student_login():
    if request.method == "POST":
        email = request.form.get("email", "").strip()
        password = request.form.get("password", "").strip()

        if not email or not password:
            flash("Email and password are required!", "error")
            return render_template("student_login.html")

        try:
            conn = get_db_connection()
            cur = conn.cursor()

            cur.execute("""
                SELECT name FROM students
                WHERE email=? AND password=?
            """, (email, password))

            user = cur.fetchone()
            conn.close()

            if user:
                session["student"] = user[0]
                flash(f"Welcome {user[0]}!", "success")
                return redirect("/student")

            flash("Invalid email or password!", "error")
            return render_template("student_login.html")
        except Exception as e:
            flash("Login failed! Please try again.", "error")
            return render_template("student_login.html")

    return render_template("student_login.html")


# ============= STUDENT DASHBOARD ================

@app.route("/student")
def student():
    if "student" not in session:
        return redirect("/student_login")

    try:
        conn = get_db_connection()
        cur = conn.cursor()

        cur.execute("""
            SELECT id, reason, status, date_time
            FROM requests
            WHERE student=?
        """, (session["student"],))

        data = cur.fetchall()
        conn.close()

        return render_template(
            "student_dashboard.html",
            data=data,
            username=session["student"]
        )
    except Exception as e:
        flash("Error loading dashboard!", "error")
        return redirect("/student_login")



# ============= APPLY BONAFIDE ================

@app.route("/apply", methods=["GET","POST"])
def apply():
    if "student" not in session:
        return redirect("/student_login")

    if request.method == "POST":
        reason = request.form.get("reason", "").strip()

        if not reason:
            flash("Please provide a reason!", "error")
            return render_template("apply.html")

        if len(reason) < 4:
            flash("Reason must be at least 04 characters long!", "error")
            return render_template("apply.html")

        try:
            current_time = datetime.now().strftime("%d-%m-%Y %I:%M %p")

            conn = get_db_connection()
            cur = conn.cursor()

            cur.execute("""
                INSERT INTO requests
                (student, reason, status, date_time)
                VALUES (?, ?, ?, ?)
            """, (session["student"], reason, "Pending", current_time))

            conn.commit()
            conn.close()

            
            return render_template("apply.html", message="Application Submitted Successfully!")
        except Exception as e:
            flash("Error submitting application!", "error")
            return render_template("apply.html")

    return render_template("apply.html")




# ============= TEACHER LOGIN ================

@app.route("/teacher_login", methods=["GET","POST"])
def teacher_login():
    if request.method == "POST":
        username = request.form.get("username", "").strip()
        password = request.form.get("password", "").strip()

        if not username or not password:
            flash("Username and password are required!", "error")
            return render_template("teacher_login.html")

        # Change hardcoded credentials to use database in production
        if username == "teacher" and password == "1234":
            session["teacher"] = username
            flash("Teacher login successful!", "success")
            return redirect("/teacher")

        flash("Invalid username or password!", "error")
        return render_template("teacher_login.html")

    return render_template("teacher_login.html")




# ============= TEACHER DASHBOARD ================

@app.route("/teacher")
def teacher():
    if "teacher" not in session:
        return redirect("/teacher_login")

    try:
        conn = get_db_connection()
        cur = conn.cursor()

        cur.execute("""
            SELECT
                requests.id,
                students.name,
                students.rollno,
                students.department,
                requests.reason,
                requests.date_time,
                requests.status
            FROM requests
            JOIN students
            ON students.name = requests.student
        """)

        data = cur.fetchall()
        conn.close()

        return render_template("teacher_dashboard.html", data=data)
    except Exception as e:
        flash("Error loading dashboard!", "error")
        return redirect("/teacher_login")

# ============= APPROVE REQUEST ================

@app.route("/approve/<int:id>")
def approve(id):
    if "teacher" not in session:
        return redirect("/teacher_login")

    try:
        conn = get_db_connection()
        cur = conn.cursor()

        cur.execute("""
            UPDATE requests
            SET status='Approved'
            WHERE id=?
        """, (id,))

        conn.commit()
        conn.close()

        flash("Request approved successfully!", "success")
        return redirect("/teacher")
    except Exception as e:
        flash("Error approving request!", "error")
        return redirect("/teacher")

# ============= REJECT REQUEST ================

@app.route("/reject/<int:id>")
def reject(id):
    if "teacher" not in session:
        return redirect("/teacher_login")

    try:
        conn = get_db_connection()
        cur = conn.cursor()

        cur.execute("""
            UPDATE requests
            SET status='Rejected'
            WHERE id=?
        """, (id,))

        conn.commit()
        conn.close()

        flash("Request rejected successfully!", "success")
        return redirect("/teacher")
    except Exception as e:
        flash("Error rejecting request!", "error")
        return redirect("/teacher")
# ============= CERTIFICATE ================

@app.route("/certificate/<int:id>")
def certificate(id):
    if "student" not in session:
        return redirect("/student_login")

    try:
        conn = get_db_connection()
        cur = conn.cursor()

        cur.execute("""
            SELECT 
                students.name,
                students.rollno,
                students.department,
                students.year,
                requests.reason,
                requests.status
            FROM students
            JOIN requests
            ON students.name=requests.student
            WHERE requests.id=?
        """, (id,))

        student = cur.fetchone()
        conn.close()

        if student and student[5] == "Approved":
            return render_template(
                "certificate.html",
                student=student,
                date=datetime.now().strftime("%d-%m-%Y"),
                college_name="SRM University",
                signature_image="SIGN.png"
            )

        flash("Certificate is not available!", "error")
        return redirect("/student")
    except Exception as e:
        flash("Error fetching certificate!", "error")
        return redirect("/student")

# ============= LOGOUT ================

@app.route("/student_logout")
def student_logout():
    session.clear()
    flash("You have been logged out!", "info")
    return redirect("/student_login")

@app.route("/teacher_logout")
def teacher_logout():
    session.clear()
    flash("You have been logged out!", "info")
    return redirect("/teacher_login")

# ============= RUN ================

if __name__ == "__main__":
    app.run(debug=True)







# ---------------- RUN ----------------


if __name__=="__main__":

    app.run(debug=True)