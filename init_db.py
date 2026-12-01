import sqlite3
import os


# Delete old database if exists

if os.path.exists("database.db"):
    os.remove("database.db")



# Create database

conn = sqlite3.connect("database.db")

cur = conn.cursor()



# ---------------- STUDENTS TABLE ----------------

cur.execute("""
CREATE TABLE students (

id INTEGER PRIMARY KEY AUTOINCREMENT,

name TEXT NOT NULL,

rollno TEXT NOT NULL,

department TEXT NOT NULL,

year TEXT NOT NULL,

email TEXT UNIQUE NOT NULL,

password TEXT NOT NULL

)
""")





# ---------------- REQUESTS TABLE ----------------

cur.execute("""
CREATE TABLE requests (

id INTEGER PRIMARY KEY AUTOINCREMENT,

student TEXT NOT NULL,

reason TEXT NOT NULL,

status TEXT NOT NULL,

date_time TEXT NOT NULL

)
""")






# ---------------- SAMPLE STUDENT ----------------


cur.execute("""
INSERT INTO students
(name, rollno, department, year, email, password)

VALUES (?, ?, ?, ?, ?, ?)

""",

(
"Student One",
"22CS001",
"CSE",
"III",
"student1@gmail.com",
"1234"
)

)






conn.commit()

conn.close()


print("✅ Database Created Successfully")