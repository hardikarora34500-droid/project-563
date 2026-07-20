from flask import Flask, render_template, request, redirect, session
import sqlite3
import threading
import webbrowser


app = Flask(__name__)
app.secret_key = "hospital_secret_key"

DATABASE = "hospital.db"


# ================= DATABASE =================

def get_db():
    conn = sqlite3.connect(DATABASE)
    conn.row_factory = sqlite3.Row
    return conn



def init_db():

    conn = get_db()
    cursor = conn.cursor()


    cursor.execute("""
    CREATE TABLE IF NOT EXISTS users(
        id INTEGER PRIMARY KEY AUTOINCREMENT,
        username TEXT UNIQUE,
        password TEXT
    )
    """)


    cursor.execute("""
    CREATE TABLE IF NOT EXISTS patients(
        id INTEGER PRIMARY KEY AUTOINCREMENT,
        name TEXT,
        age TEXT,
        disease TEXT
    )
    """)


    cursor.execute("""
    CREATE TABLE IF NOT EXISTS doctors(
        id INTEGER PRIMARY KEY AUTOINCREMENT,
        name TEXT,
        specialization TEXT
    )
    """)


    cursor.execute("""
    CREATE TABLE IF NOT EXISTS appointments(
        id INTEGER PRIMARY KEY AUTOINCREMENT,
        patient TEXT,
        doctor TEXT,
        date TEXT
    )
    """)
   


# ================= LOGIN =================

@app.route("/", methods=["GET","POST"])
def login():

    if request.method == "POST":

        username = request.form["username"]
        password = request.form["password"]


        conn = get_db()


        user = conn.execute(
            """
            SELECT * FROM users 
            WHERE username=? AND password=?
            """,
            (username,password)
        ).fetchone()


        conn.close()


        if user:

            session["username"] = username

            return redirect("/dashboard")


        return render_template(
            "login.html",
            error="Invalid username or password"
        )


    return render_template("login.html")





# ================= SIGNUP =================

@app.route("/signup", methods=["GET","POST"])
def signup():

    if request.method=="POST":

        username=request.form["username"]
        password=request.form["password"]


        conn=get_db()


        try:

            conn.execute(
                """
                INSERT INTO users(username,password)
                VALUES(?,?)
                """,
                (username,password)
            )

            conn.commit()
            conn.close()


            return redirect("/")


        except sqlite3.IntegrityError:

            conn.close()

            return render_template(
                "signup.html",
                error="Username already exists"
            )


    return render_template("signup.html")





# ================= LOGOUT =================

@app.route("/logout")
def logout():

    session.clear()

    return redirect("/")





# ================= DASHBOARD =================

@app.route("/dashboard")
def dashboard():

    if "username" not in session:
        return redirect("/")


    conn=get_db()


    patients=conn.execute(
        "SELECT COUNT(*) FROM patients"
    ).fetchone()[0]


    doctors=conn.execute(
        "SELECT COUNT(*) FROM doctors"
    ).fetchone()[0]


    appointments=conn.execute(
        "SELECT COUNT(*) FROM appointments"
    ).fetchone()[0]


    users=conn.execute(
        "SELECT COUNT(*) FROM users"
    ).fetchone()[0]


    conn.close()


    return render_template(
        "dashboard.html",
        patients=patients,
        doctors=doctors,
        appointments=appointments,
        users=users
    )





# ================= USERS DELETE =================

@app.route("/delete_user/<int:id>")
def delete_user(id):

    conn=get_db()

    conn.execute(
        "DELETE FROM users WHERE id=?",
        (id,)
    )

    conn.commit()
    conn.close()

    return redirect("/dashboard")





# ================= PATIENTS =================

@app.route("/patients", methods=["GET", "POST"])
def patients():

    if "username" not in session:
        return redirect("/")

    conn = get_db()

    if request.method == "POST":

        conn.execute(
            "INSERT INTO patients(name, age, disease) VALUES(?,?,?)",
            (
                request.form["name"],
                request.form["age"],
                request.form["disease"]
            )
        )

        conn.commit()

    data = conn.execute("SELECT * FROM patients").fetchall()

    conn.close()

    return render_template("patients.html", patients=data)
# delete pateints
@app.route("/delete_patient/<int:id>")
def delete_patient(id):

    if "username" not in session:
        return redirect("/")

    conn = get_db()

    conn.execute(
        "DELETE FROM patients WHERE id=?",
        (id,)
    )

    conn.commit()
    conn.close()

    return redirect("/patients")

# ================= DOCTORS =================

@app.route("/doctors",methods=["GET","POST"])
def doctors():

    if "username" not in session:
        return redirect("/")


    conn=get_db()


    if request.method=="POST":

        conn.execute(
            """
            INSERT INTO doctors(name,specialization)
            VALUES(?,?)
            """,
            (
                request.form["name"],
                request.form["specialization"]
            )
        )

        conn.commit()



    data=conn.execute(
        "SELECT * FROM doctors"
    ).fetchall()


    conn.close()


    return render_template(
        "doctors.html",
        doctors=data
    )





@app.route("/delete_doctor/<int:id>")
def delete_doctor(id):

    conn=get_db()

    conn.execute(
        "DELETE FROM doctors WHERE id=?",
        (id,)
    )

    conn.commit()
    conn.close()


    return redirect("/doctors")





# ================= APPOINTMENTS =================

@app.route("/appointments",methods=["GET","POST"])
def appointments():

    if "username" not in session:
        return redirect("/")


    conn=get_db()


    if request.method=="POST":

        conn.execute(
            """
            INSERT INTO appointments(patient,doctor,date)
            VALUES(?,?,?)
            """,
            (
                request.form["patient"],
                request.form["doctor"],
                request.form["date"]
            )
        )

        conn.commit()



    data=conn.execute(
        "SELECT * FROM appointments"
    ).fetchall()


    conn.close()


    return render_template(
        "appointments.html",
        appointments=data
    )





@app.route("/delete_appointment/<int:id>")
def delete_appointment(id):

    conn=get_db()

    conn.execute(
        "DELETE FROM appointments WHERE id=?",
        (id,)
    )

    conn.commit()
    conn.close()


    return redirect("/appointments")





# ================= START SERVER =================

def open_browser():

    webbrowser.open(
        "http://127.0.0.1:5000"
    )



if __name__=="__main__":

    threading.Timer(
        1,
        open_browser
    ).start()


    app.run(
        debug=True,
        use_reloader=False
    )