from flask import (
    Flask,
    render_template,
    request,
    redirect,
    send_file,
    url_for,
    session
)

from werkzeug.security import (
    generate_password_hash,
    check_password_hash
)

from predict import predict_with_confidence

import sqlite3
import os

try:
    import psycopg2
    from psycopg2.extras import RealDictCursor
    from psycopg2 import IntegrityError as PostgresIntegrityError
except ImportError:
    psycopg2 = None
    RealDictCursor = None
    PostgresIntegrityError = Exception
from datetime import datetime
import pandas as pd
from dotenv import load_dotenv
from io import BytesIO

from reportlab.lib.pagesizes import A4
from reportlab.pdfgen import canvas

load_dotenv()
# ==========================================
# Flask Application
# ==========================================

app = Flask(__name__)


# ==========================================
# Secret Key
# ==========================================

app.secret_key = "AI-Healthcare-Assistant-2026-Secret-Key-Change-Me"


# ==========================================
# Error Handlers
# ==========================================

@app.errorhandler(404)
def page_not_found(error):

    return render_template(
        "404.html"
    ), 404


@app.errorhandler(500)
def internal_server_error(error):

    return render_template(
        "500.html"
    ), 500


# ==========================================
# Login Required Helper
# ==========================================

def login_required():

    if "user_id" not in session:
        return False

    return True


# ==========================================
# Diet & Fitness Planner
# Helper Functions
# ==========================================


# ==========================================
# Calculate Daily Calories
# ==========================================

def calculate_calories(
    age,
    gender,
    height,
    weight,
    activity,
    goal
):

    # ==========================================
    # BMR Calculation
    # ==========================================

    if gender == "male":

        bmr = (
            10 * weight
            + 6.25 * height
            - 5 * age
            + 5
        )

    else:

        bmr = (
            10 * weight
            + 6.25 * height
            - 5 * age
            - 161
        )


    # ==========================================
    # Activity Multiplier
    # ==========================================

    activity_multipliers = {

        "sedentary": 1.20,

        "light": 1.375,

        "moderate": 1.55,

        "active": 1.725

    }


    multiplier = activity_multipliers.get(
        activity,
        1.20
    )


    # ==========================================
    # Maintenance Calories
    # ==========================================

    maintenance_calories = (
        bmr * multiplier
    )


    # ==========================================
    # Goal Adjustment
    # ==========================================

    if goal == "weight_loss":

        calories = (
            maintenance_calories - 400
        )

    elif goal == "weight_gain":

        calories = (
            maintenance_calories + 300
        )

    else:

        calories = maintenance_calories


    return round(calories)


# ==========================================
# Calculate Protein
# ==========================================

def calculate_protein(
    weight,
    goal
):

    if goal == "weight_loss":

        protein_min = weight * 1.4
        protein_max = weight * 1.6

    elif goal == "weight_gain":

        protein_min = weight * 1.4
        protein_max = weight * 2.0

    else:

        protein_min = weight * 1.2
        protein_max = weight * 1.6


    return (
        round(protein_min),
        round(protein_max)
    )


# ==========================================
# Generate Diet Plan
# ==========================================

def get_diet_plan(
    diet_type,
    goal
):


    # ==========================================
    # Vegetarian Diet
    # ==========================================

    if diet_type == "vegetarian":

        if goal == "weight_gain":

            return {

                "breakfast":
                    "Oats + milk + banana + nuts",

                "lunch":
                    "Roti/rice + dal + paneer + vegetables",

                "snack":
                    "Curd + fruit + peanuts",

                "dinner":
                    "Roti + paneer/tofu + vegetables",

                "bedtime":
                    "Milk"
            }


        elif goal == "weight_loss":

            return {

                "breakfast":
                    "Oats + low-fat milk + fruit",

                "lunch":
                    "2 roti + dal + vegetables + salad",

                "snack":
                    "Curd + fruit",

                "dinner":
                    "Roti + paneer/tofu + vegetables",

                "bedtime":
                    "Milk if needed"
            }


        else:

            return {

                "breakfast":
                    "Oats + milk + fruit",

                "lunch":
                    "Roti + dal + paneer + vegetables",

                "snack":
                    "Curd + fruit + nuts",

                "dinner":
                    "Roti/rice + dal + vegetables",

                "bedtime":
                    "Milk"
            }


    # ==========================================
    # Eggetarian Diet
    # ==========================================

    elif diet_type == "eggetarian":

        return {

            "breakfast":
                "Oats + milk + 2 eggs + fruit",

            "lunch":
                "Roti/rice + dal + vegetables",

            "snack":
                "Curd + fruit + nuts",

            "dinner":
                "Roti + vegetables + 2 eggs",

            "bedtime":
                "Milk"
        }


    # ==========================================
    # Non-Vegetarian Diet
    # ==========================================

    else:

        return {

            "breakfast":
                "Oats + milk + eggs + fruit",

            "lunch":
                "Rice/roti + chicken/fish + vegetables",

            "snack":
                "Curd + fruit + nuts",

            "dinner":
                "Roti + chicken/fish + vegetables",

            "bedtime":
                "Milk"
        }


# ==========================================
# Generate Exercise Plan
# ==========================================

def get_exercise_plan(
    goal,
    equipment
):

    # ==========================================
    # No Equipment
    # ==========================================

    if equipment == "none":

        if goal == "weight_loss":

            return [

                "Brisk walking - 30 minutes",

                "Bodyweight squats - 3 x 12",

                "Lunges - 3 x 10 each leg",

                "Jumping jacks - 3 x 20",

                "Mountain climbers - 3 x 15",

                "Plank - 3 x 30 seconds"

            ]

        else:

            return [

                "Bodyweight squats - 3 x 12",

                "Push-ups - 3 x 8-12",

                "Lunges - 3 x 10 each leg",

                "Glute bridges - 3 x 15",

                "Calf raises - 3 x 15",

                "Plank - 3 x 30 seconds"

            ]


    # ==========================================
    # Dumbbells
    # ==========================================

    elif equipment == "dumbbells":

        return [

            "Goblet squats - 3 x 10",

            "Dumbbell rows - 3 x 10",

            "Dumbbell shoulder press - 3 x 10",

            "Dumbbell lunges - 3 x 10",

            "Dumbbell curls - 3 x 12",

            "Plank - 3 x 30 seconds"

        ]


    # ==========================================
    # Gym
    # ==========================================

    else:

        return [

            "Squats - 3 x 8-12",

            "Bench press - 3 x 8-12",

            "Lat pulldown - 3 x 10",

            "Seated row - 3 x 10",

            "Shoulder press - 3 x 10",

            "Leg press - 3 x 10"

        ]


# ==========================================
# Disease Information
# ==========================================

disease_info = {

    "Flu": {

        "description":
            "Flu is a viral respiratory infection "
            "that can cause fever, cough, fatigue and headache.",

        "precautions": [

            "Get adequate rest",

            "Drink enough fluids",

            "Maintain good hand hygiene",

            "Avoid close contact with others when sick"

        ],

        "warning":
            "Seek medical care if symptoms are severe or getting worse."

    },


    "Common Cold": {

        "description":
            "The common cold is a usually mild respiratory "
            "infection that may cause cough, runny nose and headache.",

        "precautions": [

            "Get adequate rest",

            "Drink plenty of fluids",

            "Wash your hands regularly",

            "Avoid sharing personal items"

        ],

        "warning":
            "Consult a healthcare professional if symptoms "
            "persist or become severe."

    },


    "Typhoid": {

        "description":
            "Typhoid fever is a bacterial infection that can "
            "cause fever, headache, weakness and digestive symptoms.",

        "precautions": [

            "Drink safe and clean water",

            "Maintain good hand hygiene",

            "Eat properly cooked food",

            "Seek professional medical evaluation"

        ],

        "warning":
            "Persistent or high fever requires medical evaluation."

    },


    "Food Poisoning": {

        "description":
            "Food poisoning can cause digestive symptoms "
            "such as vomiting and may occur after consuming "
            "contaminated food or water.",

        "precautions": [

            "Drink fluids to avoid dehydration",

            "Eat light foods when tolerated",

            "Maintain proper food hygiene",

            "Avoid unsafe or contaminated food"

        ],

        "warning":
            "Seek medical care for severe dehydration, "
            "persistent vomiting or worsening symptoms."

    },


    "Fungal Infection": {

        "description":
            "Fungal infections are caused by fungi and can "
            "affect the skin or other parts of the body.",

        "precautions": [

            "Keep the affected area clean and dry",

            "Maintain good personal hygiene",

            "Avoid sharing towels or personal items",

            "Consult a qualified healthcare professional"

        ],

        "warning":
            "Seek medical advice if symptoms persist, "
            "spread, or become severe."

    }

}
# ==========================================
# Database Connection
# ==========================================

class PostgreSQLConnection:
    """Small compatibility wrapper so existing SQLite-style code can
    continue using connection.execute(...), commit(), close(), fetchone()
    and fetchall() when PostgreSQL is enabled."""

    def __init__(self, url):
        if psycopg2 is None:
            raise RuntimeError(
                "psycopg2-binary is required when DATABASE_URL is set."
            )

        self.connection = psycopg2.connect(
            url,
            cursor_factory=RealDictCursor
        )

    def execute(self, query, params=None):
        # PostgreSQL uses %s placeholders, while the original app uses ?.
        query = query.replace("?", "%s")
        cursor = self.connection.cursor()

        if params is None:
            cursor.execute(query)
        else:
            cursor.execute(query, params)

        return cursor

    def commit(self):
        self.connection.commit()

    def close(self):
        self.connection.close()


def get_db_connection():

    database_url = os.getenv("DATABASE_URL")

    # Render and local .env can use PostgreSQL.
    if database_url:
        return PostgreSQLConnection(database_url)

    # Without DATABASE_URL, keep local SQLite support.
    database_path = os.path.join(
        app.root_path,
        "database.db"
    )

    connection = sqlite3.connect(
        database_path
    )

    connection.row_factory = sqlite3.Row

    return connection


# ==========================================
# Create Database Tables
# ==========================================

def create_tables():

    connection = get_db_connection()
    database_url = os.getenv("DATABASE_URL")

    if database_url:

        # ==========================================
        # PostgreSQL Tables
        # ==========================================

        connection.execute("""
            CREATE TABLE IF NOT EXISTS users (
                id SERIAL PRIMARY KEY,
                name TEXT NOT NULL,
                email TEXT UNIQUE NOT NULL,
                password TEXT NOT NULL
            )
        """)

        connection.execute("""
            CREATE TABLE IF NOT EXISTS diagnosis_history (
                id SERIAL PRIMARY KEY,
                user_id INTEGER NOT NULL,
                disease TEXT NOT NULL,
                confidence REAL NOT NULL,
                date TEXT NOT NULL,
                symptoms TEXT,
                FOREIGN KEY (user_id) REFERENCES users(id)
            )
        """)

        connection.execute("""
            CREATE TABLE IF NOT EXISTS diet_history (
                id SERIAL PRIMARY KEY,
                user_id INTEGER NOT NULL,
                age INTEGER NOT NULL,
                gender TEXT NOT NULL,
                height REAL NOT NULL,
                weight REAL NOT NULL,
                goal TEXT NOT NULL,
                activity TEXT NOT NULL,
                diet_type TEXT NOT NULL,
                equipment TEXT NOT NULL,
                calories INTEGER NOT NULL,
                protein_min INTEGER NOT NULL,
                protein_max INTEGER NOT NULL,
                date TEXT NOT NULL,
                FOREIGN KEY (user_id) REFERENCES users(id)
            )
        """)

    else:

        # ==========================================
        # Local SQLite Tables
        # ==========================================

        connection.execute("""
            CREATE TABLE IF NOT EXISTS users (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                name TEXT NOT NULL,
                email TEXT UNIQUE NOT NULL,
                password TEXT NOT NULL
            )
        """)

        connection.execute("""
            CREATE TABLE IF NOT EXISTS diagnosis_history (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                user_id INTEGER NOT NULL,
                disease TEXT NOT NULL,
                confidence REAL NOT NULL,
                date TEXT NOT NULL,
                symptoms TEXT,
                FOREIGN KEY (user_id) REFERENCES users(id)
            )
        """)

        connection.execute("""
            CREATE TABLE IF NOT EXISTS diet_history (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                user_id INTEGER NOT NULL,
                age INTEGER NOT NULL,
                gender TEXT NOT NULL,
                height REAL NOT NULL,
                weight REAL NOT NULL,
                goal TEXT NOT NULL,
                activity TEXT NOT NULL,
                diet_type TEXT NOT NULL,
                equipment TEXT NOT NULL,
                calories INTEGER NOT NULL,
                protein_min INTEGER NOT NULL,
                protein_max INTEGER NOT NULL,
                date TEXT NOT NULL,
                FOREIGN KEY (user_id) REFERENCES users(id)
            )
        """)

    connection.commit()
    connection.close()


# ==========================================
# Home Page
# ==========================================

@app.route("/")
def home():

    return render_template(
        "index.html"
    )

# ==========================================
# Register
# ==========================================

@app.route(
    "/register",
    methods=["GET", "POST"]
)
def register():

    if request.method == "POST":

        name = request.form["name"].strip()

        email = request.form["email"].strip()

        password = request.form["password"]


        # ==========================================
        # Validate Fields
        # ==========================================

        if not name or not email or not password:

            return render_template(
                "register.html",
                error="All fields are required."
            )


        # ==========================================
        # Hash Password
        # ==========================================

        hashed_password = (
            generate_password_hash(password)
        )


        connection = get_db_connection()

        # ==========================================
        # DEBUG: Verify Render PostgreSQL Connection
        # ==========================================
        try:
            print("========== REGISTER DEBUG ==========")

            debug_info = connection.execute("""
                SELECT
                    current_database(),
                    current_user,
                    inet_server_addr(),
                    inet_server_port()
            """).fetchone()

            print("DATABASE:", debug_info["current_database"])
            print("USER:", debug_info["current_user"])
            print("SERVER:", debug_info["inet_server_addr"])
            print("PORT:", debug_info["inet_server_port"])
            print("REGISTERING EMAIL:", email)

            connection.execute(
                """
                INSERT INTO users
                (name, email, password)
                VALUES (?, ?, ?)
                """,

                (
                    name,
                    email,
                    hashed_password
                )
            )

            connection.commit()

            # ==========================================
            # DEBUG: Confirm User Was Actually Saved
            # ==========================================
            print("REGISTER INSERT COMMITTED")

            check_user = connection.execute(
                """
                SELECT id, name, email
                FROM users
                WHERE email = ?
                """,
                (email,)
            ).fetchone()

            print("INSERTED USER:", check_user)

            total_users = connection.execute(
                "SELECT COUNT(*) AS total FROM users"
            ).fetchone()

            print("TOTAL USERS:", total_users["total"])
            print("====================================")


        except (sqlite3.IntegrityError, PostgresIntegrityError):

            connection.close()

            return render_template(
                "register.html",
                error="Email already registered."
            )


        connection.close()


        return redirect(
            url_for("login")
        )


    return render_template(
        "register.html"
    )


# ==========================================
# Login
# ==========================================

@app.route(
    "/login",
    methods=["GET", "POST"]
)
def login():

    if request.method == "POST":

        email = request.form["email"].strip()

        password = request.form["password"]


        connection = get_db_connection()


        user = connection.execute(
            """
            SELECT *
            FROM users
            WHERE email = ?
            """,

            (email,)
        ).fetchone()


        connection.close()


        # ==========================================
        # Check Login
        # ==========================================

        if user and check_password_hash(
            user["password"],
            password
        ):

            session["user_id"] = user["id"]

            session["user_name"] = user["name"]


            return redirect(
                url_for("dashboard")
            )


        return render_template(
            "login.html",
            error="Invalid email or password."
        )


    return render_template(
        "login.html"
    )


# ==========================================
# Dashboard
# ==========================================

@app.route("/dashboard")
def dashboard():

    # Login check

    if not login_required():

        return redirect(
            url_for("login")
        )


    connection = get_db_connection()


    # ==========================================
    # Total Diagnoses
    # ==========================================

    total_diagnoses = connection.execute(
        """
        SELECT COUNT(*) AS total
        FROM diagnosis_history
        WHERE user_id = ?
        """,

        (session["user_id"],)
    ).fetchone()["total"]


    # ==========================================
    # Latest Diagnosis
    # ==========================================

    latest_diagnosis = connection.execute(
        """
        SELECT disease, confidence, date
        FROM diagnosis_history
        WHERE user_id = ?
        ORDER BY id DESC
        LIMIT 1
        """,

        (session["user_id"],)
    ).fetchone()


    # ==========================================
    # Disease Statistics
    # ==========================================

    disease_stats = connection.execute(
        """
        SELECT disease, COUNT(*) AS count
        FROM diagnosis_history
        WHERE user_id = ?
        GROUP BY disease
        ORDER BY count DESC
        """,

        (session["user_id"],)
    ).fetchall()


    # ==========================================
    # Most Predicted Disease
    # ==========================================

    most_predicted = connection.execute(
        """
        SELECT disease, COUNT(*) AS count
        FROM diagnosis_history
        WHERE user_id = ?
        GROUP BY disease
        ORDER BY count DESC
        LIMIT 1
        """,

        (session["user_id"],)
    ).fetchone()


    connection.close()


    # ==========================================
    # Chart Data
    # ==========================================

    chart_labels = [

        row["disease"]

        for row in disease_stats

    ]


    chart_values = [

        row["count"]

        for row in disease_stats

    ]


    # ==========================================
    # Dashboard
    # ==========================================

    return render_template(

        "dashboard.html",

        name=session["user_name"],

        total_diagnoses=total_diagnoses,

        latest_diagnosis=latest_diagnosis,

        most_predicted=most_predicted,

        chart_labels=chart_labels,

        chart_values=chart_values

    )


# ==========================================
# Diagnosis Page
# ==========================================

@app.route("/diagnosis")
def diagnosis():

    if not login_required():

        return redirect(
            url_for("login")
        )


    # Load training dataset

    data = pd.read_csv(
        "dataset/Training.csv"
    )


    # Get symptom columns

    symptoms = [

        column

        for column in data.columns

        if column != "prognosis"

    ]


    return render_template(

        "diagnosis.html",

        name=session["user_name"],

        symptoms=symptoms

    )


# ==========================================
# Diagnosis History
# ==========================================

@app.route("/history")
def history():

    if not login_required():

        return redirect(
            url_for("login")
        )


    connection = get_db_connection()


    history_data = connection.execute(
        """
        SELECT
            id,
            disease,
            confidence,
            date
        FROM diagnosis_history
        WHERE user_id = ?
        ORDER BY id DESC
        """,

        (session["user_id"],)

    ).fetchall()


    connection.close()


    return render_template(

        "history.html",

        history=history_data,

        name=session["user_name"]

    )


# ==========================================
# Delete Diagnosis History
# ==========================================

@app.route(
    "/delete-history/<int:history_id>",
    methods=["POST"]
)
def delete_history(history_id):

    if not login_required():

        return redirect(
            url_for("login")
        )


    connection = get_db_connection()


    connection.execute(
        """
        DELETE FROM diagnosis_history
        WHERE id = ? AND user_id = ?
        """,

        (
            history_id,
            session["user_id"]
        )
    )


    connection.commit()

    connection.close()


    return redirect(
        url_for("history")
    )
# ==========================================
# Diagnosis Detail
# ==========================================

@app.route("/history/<int:history_id>")
def diagnosis_detail(history_id):

    if not login_required():
        return redirect(url_for("login"))


    connection = get_db_connection()


    record = connection.execute(
        """
        SELECT
            id,
            disease,
            confidence,
            date,
            symptoms
        FROM diagnosis_history
        WHERE id = ? AND user_id = ?
        """,
        (
            history_id,
            session["user_id"]
        )
    ).fetchone()


    connection.close()


    # ==========================================
    # Record Not Found
    # ==========================================

    if record is None:

        return redirect(
            url_for("history")
        )


    # ==========================================
    # Selected Symptoms
    # ==========================================

    selected_symptoms = []


    if record["symptoms"]:

        selected_symptoms = [

            symptom.strip()

            for symptom
            in record["symptoms"].split(",")

            if symptom.strip()

        ]


    # ==========================================
    # Disease Information
    # ==========================================

    info = disease_info.get(

        record["disease"],

        {
            "description":
                "The AI model identified this "
                "condition as a possible match "
                "based on the selected symptoms.",

            "precautions": [

                "Monitor your symptoms",

                "Maintain adequate hydration and rest",

                "Maintain good personal hygiene",

                "Consult a qualified healthcare professional"

            ],

            "warning":
                "This result is not a confirmed diagnosis. "
                "Please consult a qualified healthcare professional."

        }

    )


    # ==========================================
    # Show Diagnosis Details
    # ==========================================

    return render_template(

        "diagnosis_detail.html",

        record=record,

        selected_symptoms=selected_symptoms,

        info=info,

        name=session["user_name"]

    )


# ==========================================
# Prediction
# ==========================================

@app.route(
    "/predict",
    methods=["POST"]
)
def predict():

    selected_symptoms = []

    if not login_required():

        return redirect(
            url_for("login")
        )


    # ==========================================
    # Get Selected Symptoms
    # ==========================================

    selected_symptoms = request.form.getlist(
        "symptoms"
    )

    if not selected_symptoms:

        selected_symptoms = session.get(
            "last_symptoms",
            []
        )


    # ==========================================
    # Check Symptoms
    # ==========================================

    if not selected_symptoms:

        return redirect(
            url_for("diagnosis")
        )

    # ==========================================
    # AI Prediction
    # ==========================================

    disease, confidence = predict_with_confidence(
        selected_symptoms
    )

    confidence = float(
        round(
            float(confidence),
            2
        )
    )

    # ==========================================
    # Save Last Prediction
    # ==========================================

    session["last_disease"] = disease
    session["last_confidence"] = confidence
    session["last_symptoms"] = selected_symptoms

    # ==========================================
    # Save Diagnosis History
    # ==========================================

    connection = get_db_connection()

    connection.execute(
        """
        INSERT INTO diagnosis_history
        (
            user_id,
            disease,
            confidence,
            date,
            symptoms
        )
        VALUES (?, ?, ?, ?, ?)
        """,
        (
            session["user_id"],
            disease,
            confidence,
            datetime.now().strftime(
                "%Y-%m-%d %H:%M:%S"
            ),
            ", ".join(
                selected_symptoms
            )
        )
    )

    connection.commit()
    connection.close()

    # ==========================================
    # Disease Information
    # ==========================================

    info = disease_info.get(
        disease,
        {
            "description": (
                "The AI model identified this "
                "condition as a possible match "
                "based on the selected symptoms."
            ),
            "precautions": [
                "Monitor your symptoms",
                "Maintain adequate hydration "
                "and rest",
                "Maintain good personal hygiene",
                "Consult a qualified healthcare "
                "professional for proper evaluation"
            ],
            "warning": (
                "This result is not a confirmed "
                "diagnosis. Seek professional "
                "medical advice, especially if "
                "symptoms are severe, persistent, "
                "or worsening."
            )
        }
    )

    # ==========================================
    # Show Result
    # ==========================================

    return render_template(
        "result.html",
        disease=disease,
        confidence=confidence,
        info=info,
        selected_symptoms=selected_symptoms
    )


    # ==========================================
    # Show Result
    # ==========================================

    return render_template(

        "result.html",

        disease=disease,

        confidence=confidence,

        info=info,

        selected_symptoms=selected_symptoms

    )


# ==========================================
# Download History PDF
# ==========================================

@app.route(
    "/download-history-report/<int:history_id>"
)
def download_history_report(history_id):

    if not login_required():

        return redirect(
            url_for("login")
        )


    # ==========================================
    # Get History Record
    # ==========================================

    connection = get_db_connection()


    record = connection.execute(
        """
        SELECT
            id,
            disease,
            confidence,
            date,
            symptoms
        FROM diagnosis_history
        WHERE id = ? AND user_id = ?
        """,

        (
            history_id,
            session["user_id"]
        )

    ).fetchone()


    connection.close()


    # ==========================================
    # Record Not Found
    # ==========================================

    if record is None:

        return redirect(
            url_for("history")
        )


    disease = record["disease"]

    confidence = record["confidence"]

    diagnosis_date = record["date"]

    symptoms = record["symptoms"] or ""


    selected_symptoms = [

        symptom.strip()

        for symptom in symptoms.split(",")

        if symptom.strip()

    ]


    # ==========================================
    # Create PDF
    # ==========================================

    buffer = BytesIO()


    pdf = canvas.Canvas(
        buffer,
        pagesize=A4
    )


    width, height = A4


    y = height - 60


    # ==========================================
    # Title
    # ==========================================

    pdf.setFont(
        "Helvetica-Bold",
        20
    )


    pdf.drawCentredString(
        width / 2,
        y,
        "AI Healthcare Diagnosis Assistant"
    )


    y -= 50


    # ==========================================
    # Report Title
    # ==========================================

    pdf.setFont(
        "Helvetica-Bold",
        16
    )


    pdf.drawString(
        50,
        y,
        "Diagnosis History Report"
    )


    y -= 40


    # ==========================================
    # User Information
    # ==========================================

    pdf.setFont(
        "Helvetica",
        11
    )


    pdf.drawString(
        50,
        y,
        f"Patient/User: {session.get('user_name', 'User')}"
    )


    y -= 25


    pdf.drawString(
        50,
        y,
        f"Diagnosis Date: {diagnosis_date}"
    )


    y -= 40


    # ==========================================
    # Prediction
    # ==========================================

    pdf.setFont(
        "Helvetica-Bold",
        13
    )


    pdf.drawString(
        50,
        y,
        "Possible Condition:"
    )


    pdf.setFont(
        "Helvetica",
        12
    )


    pdf.drawString(
        190,
        y,
        str(disease)
    )


    y -= 30


    # ==========================================
    # Confidence
    # ==========================================

    pdf.setFont(
        "Helvetica-Bold",
        13
    )


    pdf.drawString(
        50,
        y,
        "Model Confidence:"
    )


    pdf.setFont(
        "Helvetica",
        12
    )


    pdf.drawString(
        190,
        y,
        f"{confidence}%"
    )


    y -= 40


    # ==========================================
    # Selected Symptoms
    # ==========================================

    pdf.setFont(
        "Helvetica-Bold",
        13
    )


    pdf.drawString(
        50,
        y,
        "Selected Symptoms:"
    )


    y -= 25


    pdf.setFont(
        "Helvetica",
        11
    )


    if selected_symptoms:

        for symptom in selected_symptoms:

            symptom_name = symptom.replace(
                "_",
                " "
            ).title()


            pdf.drawString(
                70,
                y,
                f"- {symptom_name}"
            )


            y -= 20


            if y < 100:

                pdf.showPage()

                y = height - 60


                pdf.setFont(
                    "Helvetica",
                    11
                )


    else:

        pdf.drawString(
            70,
            y,
            "Symptoms not available."
        )


        y -= 20


    # ==========================================
    # Medical Disclaimer
    # ==========================================

    y -= 25


    if y < 120:

        pdf.showPage()

        y = height - 60


    pdf.setFont(
        "Helvetica-Bold",
        12
    )


    pdf.drawString(
        50,
        y,
        "Medical Disclaimer"
    )


    y -= 25


    pdf.setFont(
        "Helvetica",
        10
    )


    disclaimer = (

        "This report is generated by an educational "
        "AI prototype. The prediction is not a "
        "confirmed medical diagnosis and should not "
        "replace professional medical advice."

    )


    words = disclaimer.split()

    line = ""


    for word in words:

        if pdf.stringWidth(
            line + word,
            "Helvetica",
            10
        ) < 500:

            line += word + " "

        else:

            pdf.drawString(
                50,
                y,
                line
            )


            y -= 15


            line = word + " "


    if line:

        pdf.drawString(
            50,
            y,
            line
        )


    # ==========================================
    # Finish PDF
    # ==========================================

    pdf.save()


    buffer.seek(0)


    return send_file(

        buffer,

        as_attachment=True,

        download_name=
            "diagnosis_history_report.pdf",

        mimetype=
            "application/pdf"

    )
# ==========================================
# Diet & Fitness Planner
# ==========================================

@app.route(
    "/diet-planner",
    methods=["GET", "POST"]
)
def diet_planner():

    # ==========================================
    # Login Check
    # ==========================================

    if not login_required():

        return redirect(
            url_for("login")
        )


    # ==========================================
    # Open Planner
    # ==========================================

    if request.method == "GET":

        return render_template(

            "diet_planner.html",

            name=session["user_name"],

            result=False

        )


    # ==========================================
    # Get Form Data
    # ==========================================

    try:

        age = int(
            request.form.get("age")
        )

        gender = request.form.get(
            "gender"
        )

        height = float(
            request.form.get("height")
        )

        weight = float(
            request.form.get("weight")
        )

        goal = request.form.get(
            "goal"
        )

        activity = request.form.get(
            "activity"
        )

        diet_type = request.form.get(
            "diet_type"
        )

        equipment = request.form.get(
            "equipment"
        )

    except (TypeError, ValueError):

        return render_template(

            "diet_planner.html",

            name=session["user_name"],

            result=False,

            error=
                "Please enter valid information."

        )


    # ==========================================
    # Basic Validation
    # ==========================================

    if (
        age <= 0
        or height <= 0
        or weight <= 0
    ):

        return render_template(

            "diet_planner.html",

            name=session["user_name"],

            result=False,

            error=
                "Please enter valid age, height and weight."

        )


    # ==========================================
    # Calculate Calories
    # ==========================================

    calories = calculate_calories(

        age,

        gender,

        height,

        weight,

        activity,

        goal

    )


    # ==========================================
    # Calculate Protein
    # ==========================================

    protein_min, protein_max = (
        calculate_protein(

            weight,

            goal

        )
    )


    # ==========================================
    # Generate Diet Plan
    # ==========================================

    diet_plan = get_diet_plan(

        diet_type,

        goal

    )


    # ==========================================
    # Generate Exercise Plan
    # ==========================================

    exercise_plan = get_exercise_plan(

        goal,

        equipment

    )


    # ==========================================
    # Save Diet Planner Record
    # ==========================================

    connection = get_db_connection()


    connection.execute(

        """
        INSERT INTO diet_history
        (
            user_id,
            age,
            gender,
            height,
            weight,
            goal,
            activity,
            diet_type,
            equipment,
            calories,
            protein_min,
            protein_max,
            date
        )
        VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?)
        """,

        (

            session["user_id"],

            age,

            gender,

            height,

            weight,

            goal,

            activity,

            diet_type,

            equipment,

            calories,

            protein_min,

            protein_max,

            datetime.now().strftime(
                "%Y-%m-%d %H:%M:%S"
            )

        )

    )


    connection.commit()

    connection.close()


    # ==========================================
    # Display Names
    # ==========================================

    goal_names = {

        "weight_loss":
            "Weight Loss",

        "weight_gain":
            "Weight Gain",

        "maintenance":
            "Maintain Weight"

    }


    activity_names = {

        "sedentary":
            "Work From Home / Sedentary",

        "light":
            "Light Activity",

        "moderate":
            "Moderate Activity",

        "active":
            "Very Active"

    }


    goal_display = goal_names.get(

        goal,

        "Maintain Weight"

    )


    activity_display = activity_names.get(

        activity,

        "Work From Home / Sedentary"

    )


    # ==========================================
    # Show Result
    # ==========================================

    return render_template(

        "diet_planner.html",

        name=session["user_name"],

        result=True,

        age=age,

        gender=gender,

        height=height,

        weight=weight,

        goal=goal_display,

        activity=activity_display,

        calories=calories,

        protein_min=protein_min,

        protein_max=protein_max,

        diet_plan=diet_plan,

        exercise_plan=exercise_plan

    )


# ==========================================
# Diet History
# ==========================================

@app.route("/diet-history")
def diet_history():

    if not login_required():

        return redirect(
            url_for("login")
        )


    connection = get_db_connection()


    history_data = connection.execute(

        """
        SELECT
            id,
            age,
            gender,
            height,
            weight,
            goal,
            activity,
            diet_type,
            equipment,
            calories,
            protein_min,
            protein_max,
            date
        FROM diet_history
        WHERE user_id = ?
        ORDER BY id DESC
        """,

        (
            session["user_id"],
        )

    ).fetchall()


    connection.close()


    return render_template(

        "diet_history.html",

        history=history_data,

        name=session["user_name"]

    )


# ==========================================
# Delete Diet History
# ==========================================

@app.route(
    "/delete-diet-history/<int:history_id>",
    methods=["POST"]
)
def delete_diet_history(history_id):

    if not login_required():

        return redirect(
            url_for("login")
        )


    connection = get_db_connection()


    connection.execute(

        """
        DELETE FROM diet_history
        WHERE id = ? AND user_id = ?
        """,

        (

            history_id,

            session["user_id"]

        )

    )


    connection.commit()

    connection.close()


    return redirect(

        url_for("diet_history")

    )


# ==========================================
# Diet History Detail
# ==========================================

@app.route(
    "/diet-history/<int:history_id>"
)
def diet_history_detail(history_id):

    if not login_required():

        return redirect(
            url_for("login")
        )


    connection = get_db_connection()


    record = connection.execute(

        """
        SELECT
            id,
            age,
            gender,
            height,
            weight,
            goal,
            activity,
            diet_type,
            equipment,
            calories,
            protein_min,
            protein_max,
            date
        FROM diet_history
        WHERE id = ? AND user_id = ?
        """,

        (

            history_id,

            session["user_id"]

        )

    ).fetchone()


    connection.close()


    # ==========================================
    # Record Not Found
    # ==========================================

    if record is None:

        return redirect(
            url_for("diet_history")
        )


    # ==========================================
    # Generate Diet Plan
    # ==========================================

    diet_plan = get_diet_plan(

        record["diet_type"],

        record["goal"]

    )


    # ==========================================
    # Generate Exercise Plan
    # ==========================================

    exercise_plan = get_exercise_plan(

        record["goal"],

        record["equipment"]

    )


    # ==========================================
    # Show Diet Details
    # ==========================================

    return render_template(

        "diet_history_detail.html",

        record=record,

        diet_plan=diet_plan,

        exercise_plan=exercise_plan,

        name=session["user_name"]

    )


# ==========================================
# Logout
# ==========================================

@app.route("/logout")
def logout():

    session.clear()


    return redirect(

        url_for("login")

    )


# ==========================================
# Start Application
# ==========================================

if __name__ == "__main__":

    create_tables()


    app.run(

        debug=True

    )