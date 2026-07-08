from flask import Flask, request, jsonify
from flask_cors import CORS
from flask_jwt_extended import JWTManager, create_access_token, jwt_required, get_jwt_identity
from werkzeug.security import generate_password_hash, check_password_hash
from datetime import timedelta
import sqlite3
import os

app = Flask(__name__)
CORS(app, origins=["http://localhost:3000"])

app.config["JWT_SECRET_KEY"] = "tn-gov-scheme-secret-key-2024"
app.config["JWT_ACCESS_TOKEN_EXPIRES"] = timedelta(hours=24)

jwt = JWTManager(app)

# ─────────────────────────────────────────────
# SQLite setup
# ─────────────────────────────────────────────

DB_PATH = os.path.join(os.path.dirname(__file__), "users.db")

def get_db():
    conn = sqlite3.connect(DB_PATH)
    conn.row_factory = sqlite3.Row
    return conn

def init_db():
    with get_db() as conn:
        conn.execute("""
            CREATE TABLE IF NOT EXISTS users (
                id       INTEGER PRIMARY KEY AUTOINCREMENT,
                name     TEXT    NOT NULL,
                email    TEXT    NOT NULL UNIQUE,
                password TEXT    NOT NULL
            )
        """)
        conn.commit()

init_db()

# ─────────────────────────────────────────────
# AUTH ROUTES
# ─────────────────────────────────────────────

@app.route("/api/register", methods=["POST"])
def register():
    data = request.get_json()
    name     = data.get("name", "").strip()
    email    = data.get("email", "").strip().lower()
    password = data.get("password", "")

    if not name or not email or not password:
        return jsonify({"error": "All fields are required"}), 400

    hashed_pw = generate_password_hash(password)
    try:
        with get_db() as conn:
            conn.execute(
                "INSERT INTO users (name, email, password) VALUES (?, ?, ?)",
                (name, email, hashed_pw)
            )
            conn.commit()
    except sqlite3.IntegrityError:
        return jsonify({"error": "Email already registered"}), 409

    return jsonify({"message": "Registration successful"}), 201


@app.route("/api/login", methods=["POST"])
def login():
    data     = request.get_json()
    email    = data.get("email", "").strip().lower()
    password = data.get("password", "")

    with get_db() as conn:
        user = conn.execute(
            "SELECT * FROM users WHERE email = ?", (email,)
        ).fetchone()

    if not user or not check_password_hash(user["password"], password):
        return jsonify({"error": "Invalid credentials"}), 401

    token = create_access_token(identity=email)
    return jsonify({"token": token, "name": user["name"]}), 200


@app.route("/api/me", methods=["GET"])
@jwt_required()
def me():
    email = get_jwt_identity()
    with get_db() as conn:
        user = conn.execute(
            "SELECT * FROM users WHERE email = ?", (email,)
        ).fetchone()
    if not user:
        return jsonify({"error": "User not found"}), 404
    return jsonify({"name": user["name"], "email": user["email"]}), 200


# ─────────────────────────────────────────────
# SCHEMES LIST
# ─────────────────────────────────────────────

SCHEMES = [
    {
        "id": "cmr",
        "name": "Chief Minister's Relief Fund",
        "category": "Financial Aid",
        "icon": "💰",
        "description": "Emergency financial assistance for Tamil Nadu residents in distress."
    },
    {
        "id": "tamil_pudhalvan",
        "name": "Tamil Pudhalvan Scheme",
        "category": "Education",
        "icon": "🎓",
        "description": "₹1000/month scholarship for boy students from govt schools pursuing higher education."
    },
    {
        "id": "kalaignar_kanavu_illam",
        "name": "Kalaignar Kanavu Illam Scheme",
        "category": "Housing",
        "icon": "🏡",
        "description": "Free permanent concrete house for BPL hut-dwelling families in rural Tamil Nadu."
    },
    {
        "id": "free_laptop",
        "name": "Free Laptop Scheme",
        "category": "Education",
        "icon": "💻",
        "description": "Free laptops to government school students entering Class 11 and college."
    },
    {
        "id": "kalaignar_insurance",
        "name": "Kalaignar Arugha Kaapitu Thittam (Health Insurance)",
        "category": "Health",
        "icon": "🏥",
        "description": "Free health insurance cover up to ₹5 lakh for eligible families."
    },
    {
        "id": "pattali_makkal",
        "name": "Pattali Makkal Welfare Scheme",
        "category": "Community Welfare",
        "icon": "🤝",
        "description": "Educational and financial benefits for OBC communities in Tamil Nadu."
    },
    {
        "id": "farmer_loan",
        "name": "CM Farmer Loan Waiver",
        "category": "Agriculture",
        "icon": "🌾",
        "description": "Agricultural loan waiver scheme for small and marginal farmers."
    },
    {
        "id": "tamilnadu_housing",
        "name": "Tamil Nadu Housing Board Scheme",
        "category": "Housing",
        "icon": "🏠",
        "description": "Affordable housing for EWS/LIG/MIG families under TNHB government housing projects."
    },
    {
        "id": "mukhyamantri_breakfast",
        "name": "Mukhyamantri Breakfast Scheme",
        "category": "Education & Nutrition",
        "icon": "🥣",
        "description": "Free breakfast for students in government primary schools across TN."
    },
    {
        "id": "pudhumai_penn",
        "name": "Pudhumai Penn Scheme",
        "category": "Education",
        "icon": "👩‍🎓",
        "description": "₹1000/month scholarship for girl students studying in government colleges."
    },
]


@app.route("/api/schemes", methods=["GET"])
@jwt_required()
def get_schemes():
    return jsonify(SCHEMES), 200


# ─────────────────────────────────────────────
# ELIGIBILITY CRITERIA (per scheme)
# ─────────────────────────────────────────────

CRITERIA = {
    "cmr": {
        "fields": [
            {"id": "state", "label": "State of Residence", "type": "select",
             "options": ["Tamil Nadu", "Other"]},
            {"id": "income", "label": "Annual Family Income (₹)", "type": "number"},
            {"id": "situation", "label": "Nature of Emergency", "type": "select",
             "options": ["Medical Emergency", "Natural Disaster", "Death in Family",
                         "Fire/Flood Damage", "Other"]},
        ],
        "apply_link": "https://eservices.tn.gov.in/eservicesnew/index.html",
        "check": lambda d: (
            d.get("state") == "Tamil Nadu" and
            int(d.get("income", 999999)) <= 250000 and
            d.get("situation") in ["Medical Emergency","Natural Disaster","Death in Family","Fire/Flood Damage","Other"]
        )
    },
    "tamil_pudhalvan": {
        "fields": [
            {"id": "state",       "label": "State of Residence", "type": "select",
             "options": ["Tamil Nadu", "Other"]},
            {"id": "gender",      "label": "Gender", "type": "select",
             "options": ["Male", "Female", "Other"]},
            {"id": "school_bg",   "label": "Studied Class 6-12 in Government / Govt-Aided Tamil Medium School?", "type": "select",
             "options": ["Yes", "No"]},
            {"id": "course_type", "label": "Currently Enrolled In", "type": "select",
             "options": ["UG Degree", "Diploma", "ITI", "Integrated Course", "Not Enrolled"]},
            {"id": "other_scholarship", "label": "Are you receiving any other scholarship?", "type": "select",
             "options": ["Yes", "No"]},
        ],
        "apply_link": "https://www.tnsocialwelfare.tn.gov.in/en/specilisationswoman-welfare/tamil-pudhalvan",
        "check": lambda d: (
            d.get("state") == "Tamil Nadu" and
            d.get("gender") == "Male" and
            d.get("school_bg") == "Yes" and
            d.get("course_type") in ["UG Degree", "Diploma", "ITI", "Integrated Course"]
        )
    },
    "kalaignar_kanavu_illam": {
        "fields": [
            {"id": "state",       "label": "State of Residence", "type": "select",
             "options": ["Tamil Nadu", "Other"]},
            {"id": "area",        "label": "Area of Residence", "type": "select",
             "options": ["Rural", "Urban"]},
            {"id": "house_type",  "label": "Current House Type", "type": "select",
             "options": ["Hut / Thatched House", "Kutcha House", "Pucca House"]},
            {"id": "bpl",         "label": "Do you belong to BPL (Below Poverty Line)?", "type": "select",
             "options": ["Yes", "No"]},
            {"id": "own_land",    "label": "Do you own land / house site (Patta)?", "type": "select",
             "options": ["Yes", "No"]},
        ],
        "apply_link": "https://tnrd.tn.gov.in/",
        "check": lambda d: (
            d.get("state") == "Tamil Nadu" and
            d.get("area") == "Rural" and
            d.get("house_type") in ["Hut / Thatched House", "Kutcha House"] and
            d.get("bpl") == "Yes" and
            d.get("own_land") == "Yes"
        )
    },
    "free_laptop": {
        "fields": [
            {"id": "state",         "label": "State of Residence", "type": "select",
             "options": ["Tamil Nadu", "Other"]},
            {"id": "school_type",   "label": "School/College Type", "type": "select",
             "options": ["Government", "Government-Aided", "Private", "Other"]},
            {"id": "studying_class","label": "Currently Studying", "type": "select",
             "options": ["Class 11", "Class 12", "First Year UG", "Other"]},
            {"id": "income",        "label": "Annual Family Income (₹)", "type": "number"},
        ],
        "apply_link": "https://elcotlaptop.tn.gov.in/home",
        "check": lambda d: (
            d.get("state") == "Tamil Nadu" and
            d.get("school_type") in ["Government", "Government-Aided"] and
            d.get("studying_class") in ["Class 11","Class 12", "First Year UG"] and
            int(d.get("income", 999999)) <= 200000
        )
    },
    "kalaignar_insurance": {
        "fields": [
            {"id": "state",        "label": "State of Residence", "type": "select",
             "options": ["Tamil Nadu", "Other"]},
            {"id": "ration_card",  "label": "Do you have a Ration Card?", "type": "select",
             "options": ["Yes - Green/Khaki (BPL)", "Yes - White/Other", "No"]},
            {"id": "income",       "label": "Annual Family Income (₹)", "type": "number"},
        ],
        "apply_link": "https://www.cmchistn.com/",
        "check": lambda d: (
            d.get("state") == "Tamil Nadu" and
            d.get("ration_card") in ["Yes - Green/Khaki (BPL)", "Yes - White/Other"] and
            int(d.get("income", 999999)) <= 150000
        )
    },
    "pattali_makkal": {
        "fields": [
            {"id": "state",     "label": "State of Residence", "type": "select",
             "options": ["Tamil Nadu", "Other"]},
            {"id": "community", "label": "Community", "type": "select",
             "options": ["OBC", "MBC", "BC", "SC", "ST", "General"]},
            {"id": "income",    "label": "Annual Family Income (₹)", "type": "number"},
        ],
        "apply_link": "https://www.myscheme.gov.in/search/state/Tamil%20Nadu",
        "check": lambda d: (
            d.get("state") == "Tamil Nadu" and
            d.get("community") in ["OBC","MBC","BC"] and
            int(d.get("income", 999999)) <= 200000
        )
    },
    "farmer_loan": {
        "fields": [
            {"id": "state",      "label": "State of Residence", "type": "select",
             "options": ["Tamil Nadu", "Other"]},
            {"id": "occupation", "label": "Occupation", "type": "select",
             "options": ["Farmer", "Agricultural Laborer", "Other"]},
            {"id": "land",       "label": "Land Holdings (Acres)", "type": "number"},
            {"id": "has_loan",   "label": "Have existing agricultural loan?", "type": "select",
             "options": ["Yes", "No"]},
        ],
        "apply_link": "https://www.tnagrisnet.tn.gov.in/home/schemes/en",
        "check": lambda d: (
            d.get("state") == "Tamil Nadu" and
            d.get("occupation") == "Farmer" and
            float(d.get("land", 0)) <= 5 and
            d.get("has_loan") == "Yes"
        )
    },
    "tamilnadu_housing": {
        "fields": [
            {"id": "state",      "label": "State of Residence", "type": "select",
             "options": ["Tamil Nadu", "Other"]},
            {"id": "income",     "label": "Annual Family Income (₹)", "type": "number"},
            {"id": "own_house",  "label": "Do you own a house?", "type": "select",
             "options": ["No", "Yes"]},
            {"id": "age",        "label": "Age", "type": "number"},
        ],
        "apply_link": "https://tnhb.tn.gov.in/",
        "check": lambda d: (
            d.get("state") == "Tamil Nadu" and
            int(d.get("income", 999999)) <= 300000 and
            d.get("own_house") == "No" and
            int(d.get("age", 0)) >= 21
        )
    },
    "mukhyamantri_breakfast": {
        "fields": [
            {"id": "state",       "label": "State of Residence", "type": "select",
             "options": ["Tamil Nadu", "Other"]},
            {"id": "school_type", "label": "School Type", "type": "select",
             "options": ["Government Primary School", "Government-Aided Primary School", "Private", "Government High School"]},
            {"id": "grade",       "label": "Class / Grade", "type": "select",
             "options": ["1","2","3","4","5","6 or above"]},
        ],
        "apply_link": "https://www.tnsocialwelfare.tn.gov.in/en/specilisationsnutritious-meal-programme/chief-ministers-breakfast-scheme",
        "check": lambda d: (
            d.get("state") == "Tamil Nadu" and
            d.get("school_type") in ["Government Primary School", "Government-Aided Primary School"] and
            d.get("grade") in ["1","2","3","4","5"]
        )
    },
    "pudhumai_penn": {
        "fields": [
            {"id": "state",       "label": "State of Residence", "type": "select",
             "options": ["Tamil Nadu", "Other"]},
            {"id": "gender",      "label": "Gender", "type": "select",
             "options": ["Female", "Male", "Other"]},
            {"id": "school_bg",   "label": "Studied 6-12 in Government School?", "type": "select",
             "options": ["Yes", "No"]},
            {"id": "college_type","label": "Current College Type", "type": "select",
             "options": ["Government College", "Government-Aided College", "Private", "Other"]},
            {"id": "studying",    "label": "Currently Enrolled?", "type": "select",
             "options": ["Yes", "No"]},
        ],
        "apply_link": "https://www.tnsocialwelfare.tn.gov.in/en/specilisationswoman-welfare/pudhumai-penn",
        "check": lambda d: (
            d.get("state") == "Tamil Nadu" and
            d.get("gender") == "Female" and
            d.get("school_bg") == "Yes" and
            d.get("college_type") in ["Government College", "Government-Aided College"] and
            d.get("studying") == "Yes"
        )
    },
}


@app.route("/api/schemes/<scheme_id>/criteria", methods=["GET"])
@jwt_required()
def get_criteria(scheme_id):
    if scheme_id not in CRITERIA:
        return jsonify({"error": "Scheme not found"}), 404
    scheme_info = next((s for s in SCHEMES if s["id"] == scheme_id), {})
    return jsonify({
        "scheme": scheme_info,
        "fields": CRITERIA[scheme_id]["fields"],
    }), 200


@app.route("/api/schemes/<scheme_id>/check", methods=["POST"])
@jwt_required()
def check_eligibility(scheme_id):
    if scheme_id not in CRITERIA:
        return jsonify({"error": "Scheme not found"}), 404

    data      = request.get_json()
    criteria  = CRITERIA[scheme_id]
    try:
        eligible = criteria["check"](data)
    except Exception:
        eligible = False

    return jsonify({
        "eligible":   eligible,
        "apply_link": criteria["apply_link"] if eligible else None,
    }), 200


if __name__ == "__main__":
    app.run(debug=True, port=5000)
