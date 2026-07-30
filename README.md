# 🏦 NexaBank — Online Banking System

A full-stack online banking system with a stunning **Glassmorphism** UI.

## 🚀 Tech Stack
- **Backend:** Python + Flask
- **Frontend:** HTML5 + CSS3 (Glassmorphism) + Vanilla JS
- **Database:** JSON file (`data/users.json`)

## 📁 Project Structure
```
banking_system/
├── app.py                  # Flask backend (all APIs)
├── requirements.txt
├── data/
│   └── users.json          # JSON database
└── templates/
    ├── login.html           # Login & Register page
    ├── dashboard.html       # Main dashboard
    ├── transfer.html        # Transfer via mobile/account
    ├── transactions.html    # Transaction history
    ├── loan.html            # Loan application + EMI calculator
    └── cibil.html           # CIBIL Score with gauge chart
```

## ⚡ Setup & Run

### 1. Install dependencies
```bash
pip install flask
```

### 2. Run the server
```bash
python app.py
```

### 3. Open in browser
```
http://localhost:5000
```

## 🔐 Demo Account
| Field    | Value              |
|----------|--------------------|
| Email    | rahul@example.com  |
| Password | password123        |

## ✨ Features
- ✅ Login & Register with session management
- ✅ Dashboard with balance, stats, recent transactions
- ✅ Transfer via **Mobile Number** or **Bank Account No**
- ✅ Full transaction history with filters & search
- ✅ Loan application (Personal, Home, Car, Education, Business)
- ✅ Live EMI Calculator with interest breakdown
- ✅ CIBIL Score with animated gauge chart & factor analysis
- ✅ Glassmorphism UI with animated blobs & dark theme

## 🎨 Design
- Glassmorphism dark theme
- Animated gradient blobs
- Google Fonts: Syne + DM Sans
- Fully responsive sidebar navigation
- Smooth animations throughout
