# 🏛️ Tamil Nadu Government Scheme Recommender

A full-stack web app that helps citizens check eligibility for 10 Tamil Nadu government schemes.

## Tech Stack
| Layer    | Technology              |
|----------|------------------------|
| Backend  | Python Flask + JWT Auth |
| Frontend | React + React Router    |
| Database | MongoDB                 |
| Styling  | Custom CSS              |

---

## 📁 Project Structure

```
gov-scheme-recommender/
├── backend/
│   ├── app.py              ← Flask API (auth + schemes + eligibility)
│   └── requirements.txt
└── frontend/
    ├── public/index.html
    ├── package.json
    └── src/
        ├── App.js               ← Routes + Auth Context
        ├── index.js / index.css
        ├── components/
        │   └── Navbar.js
        └── pages/
            ├── AuthPage.js       ← Login / Register
            ├── SchemesPage.js    ← 10 Scheme Cards
            └── EligibilityPage.js← Form + Result
```

---

## ⚙️ Setup Instructions

### Prerequisites
- Python 3.9+
- Node.js 18+
- MongoDB (local or Atlas)

---

### 1. Backend Setup

```bash
cd backend
pip install -r requirements.txt

# Optional: set MongoDB URI (default: localhost)
export MONGO_URI="mongodb://localhost:27017/"

python app.py
# Runs on http://localhost:5000
```

---

### 2. Frontend Setup

```bash
cd frontend
npm install
npm start
# Runs on http://localhost:3000
```

---

## 🗺️ API Endpoints

| Method | Endpoint                         | Auth  | Description              |
|--------|----------------------------------|-------|--------------------------|
| POST   | /api/register                    | ❌    | Register new user        |
| POST   | /api/login                       | ❌    | Login, get JWT token     |
| GET    | /api/me                          | ✅    | Get logged-in user info  |
| GET    | /api/schemes                     | ✅    | List all 10 schemes      |
| GET    | /api/schemes/:id/criteria        | ✅    | Get form fields for scheme|
| POST   | /api/schemes/:id/check           | ✅    | Check eligibility        |

---

## 📋 10 Tamil Nadu Schemes

| # | Scheme | Key Criteria |
|---|--------|-------------|
| 1 | Chief Minister's Relief Fund | TN resident, income ≤ ₹2.5L, emergency |
| 2 | Amma Unavagam | TN resident, Indian citizen |
| 3 | Moovalur Marriage Assistance | Female, age ≥ 18, income ≤ ₹72K, 10th pass |
| 4 | Free Laptop Scheme | Govt school, Class 11 / 1st yr UG, income ≤ ₹2L |
| 5 | Kalaignar Health Insurance | TN resident, ration card, income ≤ ₹1.5L |
| 6 | Pattali Makkal Welfare | OBC/MBC/BC community, income ≤ ₹2L |
| 7 | CM Farmer Loan Waiver | Farmer, land ≤ 5 acres, existing loan |
| 8 | TN Housing Board | No own house, BPL/APL card, income ≤ ₹1L |
| 9 | Mukhyamantri Breakfast | Govt primary school student, Class 1-5 |
| 10| Pudhumai Penn | Female, govt school → govt college, enrolled |

---

## 🔒 Security
- Passwords hashed with Werkzeug (PBKDF2-SHA256)
- JWT tokens with 24h expiry
- All scheme routes protected by JWT middleware
- CORS restricted to localhost:3000

---

## 👨‍💻 Team / Project
Final Semester Project — Government Scheme Recommender  
B.E. / B.Tech Computer Science
