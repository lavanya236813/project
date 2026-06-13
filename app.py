from flask import Flask, render_template_string, request, redirect, url_for
import sqlite3

app = Flask(__name__)
DB_NAME = "students.db"


def init_db():
    conn = sqlite3.connect(DB_NAME)
    cur = conn.cursor()
    cur.execute("""
        CREATE TABLE IF NOT EXISTS students (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            name TEXT NOT NULL,
            roll_no TEXT NOT NULL,
            department TEXT NOT NULL,
            marks INTEGER NOT NULL
        )
    """)
    conn.commit()
    conn.close()


def get_db_connection():
    conn = sqlite3.connect(DB_NAME)
    conn.row_factory = sqlite3.Row
    return conn


HOME_PAGE = """
<!DOCTYPE html>
<html>
<head>
    <title>Student Management System</title>
    <style>
        body { font-family: Arial, sans-serif; background: #f4f6f9; margin: 0; padding: 20px; }
        h1 { text-align: center; color: #2c3e50; }
        .container { max-width: 900px; margin: auto; background: #fff; padding: 20px;
                      border-radius: 10px; box-shadow: 0 2px 8px rgba(0,0,0,0.1); }
        table { width: 100%; border-collapse: collapse; margin-top: 15px; }
        th, td { padding: 10px; border: 1px solid #ddd; text-align: center; }
        th { background: #2c3e50; color: #fff; }
        tr:nth-child(even) { background: #f9f9f9; }
        form.inline { display: inline; }
        input[type=text], input[type=number] {
            padding: 8px; margin: 5px; border: 1px solid #ccc; border-radius: 5px;
        }
        .btn { padding: 6px 12px; border: none; border-radius: 5px; cursor: pointer; color: #fff; }
        .add-btn { background: #27ae60; }
        .edit-btn { background: #2980b9; }
        .del-btn { background: #c0392b; }
        .add-form { text-align: center; margin-top: 15px; }
    </style>
</head>
<body>
<div class="container">
    <h1>🎓 Student Management System</h1>

    <form class="add-form" method="POST" action="/add">
        <input type="text" name="name" placeholder="Name" required>
        <input type="text" name="roll_no" placeholder="Roll No" required>
        <input type="text" name="department" placeholder="Department" required>
        <input type="number" name="marks" placeholder="Marks" required>
        <button class="btn add-btn" type="submit">Add Student</button>
    </form>

    <table>
        <tr>
            <th>ID</th><th>Name</th><th>Roll No</th><th>Department</th><th>Marks</th><th>Actions</th>
        </tr>
        {% for s in students %}
        <tr>
            <td>{{ s['id'] }}</td>
            <td>{{ s['name'] }}</td>
            <td>{{ s['roll_no'] }}</td>
            <td>{{ s['department'] }}</td>
            <td>{{ s['marks'] }}</td>
            <td>
                <a class="btn edit-btn" href="/edit/{{ s['id'] }}">Edit</a>
                <form class="inline" method="POST" action="/delete/{{ s['id'] }}">
                    <button class="btn del-btn" type="submit">Delete</button>
                </form>
            </td>
        </tr>
        {% endfor %}
    </table>
</div>
</body>
</html>
"""

EDIT_PAGE = """
<!DOCTYPE html>
<html>
<head>
    <title>Edit Student</title>
    <style>
        body { font-family: Arial, sans-serif; background: #f4f6f9; padding: 50px; }
        .form-box { max-width: 400px; margin: auto; background: #fff; padding: 20px;
                     border-radius: 10px; box-shadow: 0 2px 8px rgba(0,0,0,0.1); }
        input { width: 100%; padding: 8px; margin: 8px 0; border: 1px solid #ccc; border-radius: 5px; }
        .btn { padding: 8px 16px; border: none; border-radius: 5px; background: #2980b9; color: #fff; cursor: pointer; }
        h2 { text-align: center; }
    </style>
</head>
<body>
<div class="form-box">
    <h2>Edit Student</h2>
    <form method="POST">
        <input type="text" name="name" value="{{ s['name'] }}" required>
        <input type="text" name="roll_no" value="{{ s['roll_no'] }}" required>
        <input type="text" name="department" value="{{ s['department'] }}" required>
        <input type="number" name="marks" value="{{ s['marks'] }}" required>
        <button class="btn" type="submit">Update</button>
    </form>
</div>
</body>
</html>
"""


@app.route("/")
def index():
    conn = get_db_connection()
    students = conn.execute("SELECT * FROM students").fetchall()
    conn.close()
    return render_template_string(HOME_PAGE, students=students)


@app.route("/add", methods=["POST"])
def add_student():
    name = request.form["name"]
    roll_no = request.form["roll_no"]
    department = request.form["department"]
    marks = request.form["marks"]

    conn = get_db_connection()
    conn.execute(
        "INSERT INTO students (name, roll_no, department, marks) VALUES (?, ?, ?, ?)",
        (name, roll_no, department, marks),
    )
    conn.commit()
    conn.close()
    return redirect(url_for("index"))


@app.route("/edit/<int:student_id>", methods=["GET", "POST"])
def edit_student(student_id):
    conn = get_db_connection()
    if request.method == "POST":
        name = request.form["name"]
        roll_no = request.form["roll_no"]
        department = request.form["department"]
        marks = request.form["marks"]
        conn.execute(
            "UPDATE students SET name=?, roll_no=?, department=?, marks=? WHERE id=?",
            (name, roll_no, department, marks, student_id),
        )
        conn.commit()
        conn.close()
        return redirect(url_for("index"))

    student = conn.execute("SELECT * FROM students WHERE id=?", (student_id,)).fetchone()
    conn.close()
    return render_template_string(EDIT_PAGE, s=student)


@app.route("/delete/<int:student_id>", methods=["POST"])
def delete_student(student_id):
    conn = get_db_connection()
    conn.execute("DELETE FROM students WHERE id=?", (student_id,))
    conn.commit()
    conn.close()
    return redirect(url_for("index"))


if __name__ == "__main__":
    init_db()
    app.run(debug=True)