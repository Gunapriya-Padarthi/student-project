from flask import Flask, render_template, request, redirect, url_for, session
import mysql.connector

app = Flask(__name__)
app.secret_key = "secret123"

# ---------------- DATABASE CONNECTION ----------------
def get_connection():
    return mysql.connector.connect(
        host="127.0.0.1",
        user="root",
        password="",
        database="studentdb",
        port=3306,
        use_pure=True
    )

# ---------------- STUDENT LOGIN ----------------
@app.route("/", methods=["GET", "POST"])
def login():

    if request.method == "POST":

        reg = request.form.get("reg_no")

        conn = get_connection()
        cur = conn.cursor()

        cur.execute(
            "SELECT * FROM students WHERE reg_no=%s",
            (reg,)
        )

        student = cur.fetchone()

        conn.close()

        if student:
            return render_template("result.html", student=student)
        else:
            return render_template("login.html", error="Student Not Found ❌")

    return render_template("login.html")


# ---------------- ADMIN LOGIN ----------------
@app.route("/admin", methods=["GET", "POST"])
def admin_login():

    if request.method == "POST":

        username = request.form.get("username")
        password = request.form.get("password")

        if username == "admin" and password == "admin123":

            session["admin"] = True

            return redirect(url_for("admin_dashboard"))

        else:
            return render_template(
                "admin_login.html",
                error="Invalid Login ❌"
            )

    return render_template("admin_login.html")


# ---------------- DASHBOARD ----------------
@app.route("/dashboard")
def admin_dashboard():

    if "admin" not in session:
        return redirect(url_for("admin_login"))

    conn = get_connection()
    cur = conn.cursor()

    cur.execute("SELECT * FROM students")

    students = cur.fetchall()

    conn.close()

    return render_template("dashboard.html", students=students)


# ---------------- ADD STUDENT ----------------
@app.route("/add", methods=["GET", "POST"])
def add_student():

    if "admin" not in session:
        return redirect(url_for("admin_login"))

    if request.method == "POST":

        name = request.form.get("student_name")
        reg = request.form.get("reg_no")
        attendance = request.form.get("attendance")
        study_hours = request.form.get("study_hours")
        marks = request.form.get("marks")
        assignments = request.form.get("assignments")
        result = request.form.get("result")

        conn = get_connection()
        cur = conn.cursor()

        cur.execute("""
            INSERT INTO students
            (student_name, reg_no, attendance, study_hours, previous_marks, assignments, result)
            VALUES (%s, %s, %s, %s, %s, %s, %s)
        """, (name,reg,attendance,study_hours,marks,assignments,result))

        conn.commit()
        conn.close()

        return redirect(url_for("admin_dashboard"))

    return render_template("add_student.html")


# ---------------- EDIT STUDENT ----------------
@app.route("/edit/<int:id>", methods=["GET", "POST"])
def edit_student(id):

    if "admin" not in session:
        return redirect(url_for("admin_login"))

    conn = get_connection()
    cur = conn.cursor()

    if request.method == "POST":

        name = request.form.get("student_name")
        reg = request.form.get("reg_no")
        attendance = request.form.get("attendance")
        study_hours = request.form.get("study_hours")
        marks = request.form.get("marks")
        assignments = request.form.get("assignments")
        result = request.form.get("result")

        cur.execute("""
            UPDATE students
            SET
                student_name=%s,
                reg_no=%s,
                attendance=%s,
                study_hours=%s,
                previous_marks=%s,
                assignments=%s,
                result=%s
            WHERE id=%s
        """, (
            name,
            reg,
            attendance,
            study_hours,
            marks,
            assignments,
            result,
            id
        ))

        conn.commit()
        conn.close()

        return redirect(url_for("admin_dashboard"))

    cur.execute("SELECT * FROM students WHERE id=%s", (id,))

    student = cur.fetchone()

    conn.close()

    return render_template("edit_student.html", student=student)


# ---------------- DELETE STUDENT ----------------
@app.route("/delete/<int:id>")
def delete_student(id):

    if "admin" not in session:
        return redirect(url_for("admin_login"))

    conn = get_connection()
    cur = conn.cursor()

    cur.execute("DELETE FROM students WHERE id=%s", (id,))

    conn.commit()
    conn.close()

    return redirect(url_for("admin_dashboard"))


# ---------------- LOGOUT ----------------
@app.route("/logout")
def logout():

    session.pop("admin", None)

    return redirect(url_for("admin_login"))


# ---------------- RUN APP ----------------
if __name__ == "__main__":
    app.run(debug=True)