import sqlite3
import joblib
import numpy as np
from utils.database import create_database

from flask import (
    Flask,
    render_template,
    request,
    redirect,
    session,
    send_file
)

from utils.database import create_database
from utils.pdf_generator import generate_pdf


# ==========================================
# APP CONFIG
# ==========================================

app = Flask(__name__)
app.secret_key = "AI_HEALTHCARE_SECRET_2026"

create_database()


# ==========================================
# DATABASE
# ==========================================

DB_PATH = "database/health.db"


def get_connection():
    return sqlite3.connect(DB_PATH)


# ==========================================
# LOAD ML MODEL
# ==========================================

model = joblib.load("model/model.pkl")
encoder = joblib.load("model/encoder.pkl")


# ==========================================
# HOME
# ==========================================

@app.route("/")
def home():
    return render_template("index.html")


# ==========================================
# LOGIN
# ==========================================

@app.route("/login", methods=["GET", "POST"])
def login():

    if request.method == "POST":

        email = request.form["email"]
        password = request.form["password"]

        conn = get_connection()
        cursor = conn.cursor()

        cursor.execute(
            """
            SELECT id,name,email
            FROM users
            WHERE email=? AND password=?
            """,
            (email, password)
        )

        user = cursor.fetchone()
        conn.close()

        if user:

            session["user_id"] = user[0]
            session["name"] = user[1]
            session["email"] = user[2]

            return redirect("/dashboard")

        return """
        <h2>Invalid Email or Password</h2>
        <a href="/login">Try Again</a>
        """

    return render_template("login.html")


# ==========================================
# SIGNUP
# ==========================================

@app.route("/signup", methods=["GET", "POST"])
def signup():

    if request.method == "POST":

        name = request.form["name"]
        email = request.form["email"]
        password = request.form["password"]

        conn = get_connection()
        cursor = conn.cursor()

        try:

            cursor.execute(
                """
                INSERT INTO users(name,email,password)
                VALUES(?,?,?)
                """,
                (name, email, password)
            )

            conn.commit()

        except sqlite3.IntegrityError:

            conn.close()

            return """
            <h2>Email already exists.</h2>
            <a href="/signup">Go Back</a>
            """

        conn.close()

        return redirect("/login")

    return render_template("signup.html")


# ==========================================
# LOGOUT
# ==========================================

@app.route("/logout")
def logout():

    session.clear()

    return redirect("/login")


# ==========================================
# DASHBOARD
# ==========================================

# ==========================================
# DASHBOARD
# ==========================================

@app.route("/dashboard")
def dashboard():

    if "email" not in session:
        return redirect("/login")

    conn = get_connection()
    cursor = conn.cursor()

    cursor.execute(
        "SELECT COUNT(*) FROM history WHERE email=?",
        (session["email"],)
    )
    total_predictions = cursor.fetchone()[0]

    cursor.execute(
        "SELECT COUNT(*) FROM history WHERE email=? AND risk='HIGH RISK'",
        (session["email"],)
    )
    high_risk = cursor.fetchone()[0]

    cursor.execute(
        "SELECT COUNT(*) FROM history WHERE email=? AND risk='MEDIUM RISK'",
        (session["email"],)
    )
    medium_risk = cursor.fetchone()[0]

    cursor.execute(
        "SELECT COUNT(*) FROM history WHERE email=? AND risk='LOW RISK'",
        (session["email"],)
    )
    low_risk = cursor.fetchone()[0]

    conn.close()

    return render_template(
        "dashboard.html",
        name=session["name"],
        email=session["email"],
        total_predictions=total_predictions,
        high_risk=high_risk,
        medium_risk=medium_risk,
        low_risk=low_risk
    )


# ==========================================
# PREDICT
# ==========================================
@app.route("/predict", methods=["POST"])
def predict():

    if "email" not in session:
        return redirect("/login")

    try:

        age = int(request.form["age"])

        gender_text = request.form["gender"]
        gender = encoder.transform([gender_text])[0]

        bmi = float(request.form["bmi"])

        exercise_level = int(request.form["exercise_level"])
        smoking = int(request.form["smoking"])
        alcohol = int(request.form["alcohol"])

        blood_pressure = int(request.form["blood_pressure"])
        cholesterol = int(request.form["cholesterol"])
        glucose = int(request.form["glucose"])

        fatigue = int(request.form["fatigue"])
        chest_pain = int(request.form["chest_pain"])
        dizziness = int(request.form["dizziness"])

        data = np.array([[
            age,
            gender,
            bmi,
            exercise_level,
            smoking,
            alcohol,
            blood_pressure,
            cholesterol,
            glucose,
            fatigue,
            chest_pain,
            dizziness
        ]])

        prediction = model.predict(data)[0]
        probability = model.predict_proba(data)[0][1]
        risk_percent = round(probability * 100)

        if risk_percent >= 70:

            risk = "HIGH RISK"
            color = "#ef4444"
            diet = "Low Salt Diet & Avoid Junk Food"
            exercise = "45 Minutes Walking Daily"
            doctor = "Consult Cardiologist Immediately"

        elif risk_percent >= 40:

            risk = "MEDIUM RISK"
            color = "#f59e0b"
            diet = "Balanced Diet"
            exercise = "30 Minutes Exercise Daily"
            doctor = "Regular Health Checkup"

        else:

            risk = "LOW RISK"
            color = "#22c55e"
            diet = "Maintain Healthy Lifestyle"
            exercise = "20 Minutes Walk Daily"
            doctor = "Annual Health Checkup"

        conn = get_connection()
        cursor = conn.cursor()

        cursor.execute(
            """
            INSERT INTO history(email,risk,risk_percent)
            VALUES(?,?,?)
            """,
            (
                session["email"],
                risk,
                risk_percent
            )
        )

        conn.commit()
        conn.close()

        session["last_prediction"] = {

            "prediction": str(prediction),

            "risk": risk,
            "risk_percent": risk_percent,

            "diet": diet,
            "exercise": exercise,
            "doctor": doctor,

            "age": age,
            "gender": gender_text,

            "bmi": bmi,

            "blood_pressure": blood_pressure,
            "glucose": glucose,
            "cholesterol": cholesterol,

            "name": session["name"],
            "email": session["email"]
        }

        return render_template(
            "result.html",
            prediction=prediction,
            risk=risk,
            risk_percent=risk_percent,
            color=color,
            diet=diet,
            exercise=exercise,
            doctor=doctor
        )

    except Exception as e:

        return f"""
        <h2>Error</h2>
        <p>{str(e)}</p>
        <a href='/dashboard'>Go Back</a>
        """
    # ==========================================
# HISTORY
# ==========================================

@app.route("/history")
def history():

    if "email" not in session:
        return redirect("/login")

    conn = get_connection()
    cursor = conn.cursor()

    cursor.execute("""
SELECT risk, risk_percent, created_at
FROM history
WHERE email=?
ORDER BY id DESC
""",(session["email"],))

    records = cursor.fetchall()

    conn.close()

    return render_template(
        "history.html",
        records=records
    )


# ==========================================
# PROFILE
# ==========================================

@app.route("/profile")
def profile():

    if "email" not in session:
        return redirect("/login")

    return render_template(
        "profile.html",
        name=session["name"],
        email=session["email"]
    )


# ==========================================
# DOWNLOAD REPORT
# ==========================================

@app.route("/download_report")
def download_report():

    if "email" not in session:
        return redirect("/login")

    report = session.get("last_prediction")

    if report is None:
        return redirect("/dashboard")

    pdf_path = "reports/health_report.pdf"

    generate_pdf(
        filename=pdf_path,
        patient_name=report["name"],
        email=report["email"],
        age=report["age"],
        gender=report["gender"],
        risk=report["risk"],
        risk_percent=report["risk_percent"],
        bmi=report["bmi"],
        blood_pressure=report["blood_pressure"],
        glucose=report["glucose"],
        cholesterol=report["cholesterol"],
        diet=report["diet"],
        exercise=report["exercise"],
        doctor=report["doctor"]
    )

    return send_file(pdf_path, as_attachment=True)


# ==========================================
# ERROR HANDLER
# ==========================================

@app.errorhandler(404)
def page_not_found(error):

    return """
    <h1>404 - Page Not Found</h1>
    <a href='/dashboard'>Go Dashboard</a>
    """, 404


@app.errorhandler(500)
def internal_server_error(error):

    return """
    <h1>500 - Internal Server Error</h1>
    <a href='/dashboard'>Go Dashboard</a>
    """, 500


# ==========================================
# RUN APP
# ==========================================
if __name__ == "__main__":
    create_database()
    app.run(debug=True)