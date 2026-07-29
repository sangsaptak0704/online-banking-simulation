from flask import Flask, request, jsonify, session, send_from_directory
import json, os, uuid
from datetime import datetime
from functools import wraps
from flask_cors import CORS

app = Flask(__name__, static_folder='static', template_folder='templates')
CORS(app, supports_credentials=True)
app.secret_key = 'nexabank_super_secret_key_2025_!@#'
app.config['SESSION_COOKIE_SAMESITE'] = 'Lax'
app.config['SESSION_COOKIE_HTTPONLY'] = True

# Always resolve data file relative to this script, not cwd
BASE_DIR = os.path.dirname(os.path.abspath(__file__))
DATA_FILE = os.path.join(BASE_DIR, 'data', 'users.json')

# ─── Helpers ──────────────────────────────────────────────────────────────────
def load_data():
    with open(DATA_FILE, 'r') as f:
        return json.load(f)

def save_data(data):
    with open(DATA_FILE, 'w') as f:
        json.dump(data, f, indent=2)

def find_user_by_email(email):
    data = load_data()
    return next((u for u in data['users'] if u['email'] == email), None)

def find_user_by_id(uid):
    data = load_data()
    return next((u for u in data['users'] if u['id'] == uid), None)

def find_user_by_account(account_no):
    data = load_data()
    return next((u for u in data['users'] if u['account_no'] == account_no), None)

def find_user_by_phone(phone):
    data = load_data()
    return next((u for u in data['users'] if u['phone'] == phone), None)

def login_required(f):
    @wraps(f)
    def decorated(*args, **kwargs):
        if 'user_id' not in session:
            return jsonify({'success': False, 'message': 'Not authenticated'}), 401
        return f(*args, **kwargs)
    return decorated

# ─── Serve HTML Pages ──────────────────────────────────────────────────────────
@app.route('/')
def index():
    return send_from_directory('templates', 'login.html')

@app.route('/dashboard')
def dashboard():
    return send_from_directory('templates', 'dashboard.html')

@app.route('/transfer')
def transfer():
    return send_from_directory('templates', 'transfer.html')

@app.route('/transactions')
def transactions():
    return send_from_directory('templates', 'transactions.html')

@app.route('/loan')
def loan():
    return send_from_directory('templates', 'loan.html')

@app.route('/cibil')
def cibil():
    return send_from_directory('templates', 'cibil.html')

# ─── Auth APIs ────────────────────────────────────────────────────────────────
@app.route('/api/register', methods=['POST'])
def register():
    body = request.json
    name = body.get('name', '').strip()
    email = body.get('email', '').strip().lower()
    phone = body.get('phone', '').strip()
    password = body.get('password', '')

    if not all([name, email, phone, password]):
        return jsonify({'success': False, 'message': 'All fields required'})

    data = load_data()
    if any(u['email'] == email for u in data['users']):
        return jsonify({'success': False, 'message': 'Email already registered'})
    if any(u['phone'] == phone for u in data['users']):
        return jsonify({'success': False, 'message': 'Phone number already registered'})

    user_id = 'USR' + str(uuid.uuid4())[:6].upper()
    account_no = str(uuid.uuid4().int)[:10]
    new_user = {
        'id': user_id, 'name': name, 'email': email,
        'password': password, 'phone': phone,
        'account_no': account_no, 'ifsc': 'NEXA0001234',
        'balance': 1000.00, 'cibil_score': 700,
        'loans': [], 'transactions': [
            {'id': 'T001', 'type': 'credit', 'amount': 1000,
             'desc': 'Welcome Bonus', 'date': datetime.now().strftime('%Y-%m-%d'),
             'balance_after': 1000}
        ]
    }
    data['users'].append(new_user)
    save_data(data)
    session['user_id'] = user_id
    return jsonify({'success': True, 'message': 'Account created!', 'user': {
        'name': new_user['name'], 'account_no': new_user['account_no'],
        'balance': new_user['balance']
    }})

@app.route('/api/login', methods=['POST'])
def login():
    body = request.json
    email = body.get('email', '').strip().lower()
    password = body.get('password', '')
    user = find_user_by_email(email)
    if not user or user['password'] != password:
        return jsonify({'success': False, 'message': 'Invalid email or password'})
    session['user_id'] = user['id']
    return jsonify({'success': True, 'message': 'Login successful', 'user': {
        'name': user['name'], 'account_no': user['account_no'], 'balance': user['balance']
    }})

@app.route('/api/logout', methods=['POST'])
def logout():
    session.clear()
    return jsonify({'success': True})

# ─── Dashboard API ────────────────────────────────────────────────────────────
@app.route('/api/me', methods=['GET'])
@login_required
def me():
    user = find_user_by_id(session['user_id'])
    if not user:
        return jsonify({'success': False, 'message': 'User not found'})
    return jsonify({'success': True, 'user': {
        'id': user['id'], 'name': user['name'], 'email': user['email'],
        'phone': user['phone'], 'account_no': user['account_no'],
        'ifsc': user['ifsc'], 'balance': user['balance'],
        'cibil_score': user['cibil_score'],
        'recent_transactions': user['transactions'][-5:][::-1]
    }})

# ─── Transfer API ─────────────────────────────────────────────────────────────
@app.route('/api/transfer', methods=['POST'])
@login_required
def transfer_money():
    body = request.json
    transfer_to = body.get('transfer_to', '').strip()  # account_no or phone
    transfer_type = body.get('transfer_type', 'account')  # 'account' or 'mobile'
    amount = float(body.get('amount', 0))
    description = body.get('description', 'Fund Transfer').strip()

    if amount <= 0:
        return jsonify({'success': False, 'message': 'Invalid amount'})

    data = load_data()
    sender = next((u for u in data['users'] if u['id'] == session['user_id']), None)
    if not sender:
        return jsonify({'success': False, 'message': 'Sender not found'})

    if amount > sender['balance']:
        return jsonify({'success': False, 'message': 'Insufficient balance'})

    if transfer_type == 'mobile':
        receiver = next((u for u in data['users'] if u['phone'] == transfer_to), None)
    else:
        receiver = next((u for u in data['users'] if u['account_no'] == transfer_to), None)

    if not receiver:
        return jsonify({'success': False, 'message': 'Recipient not found'})
    if receiver['id'] == sender['id']:
        return jsonify({'success': False, 'message': 'Cannot transfer to yourself'})

    # Deduct from sender
    sender['balance'] -= amount
    tid_s = 'T' + str(uuid.uuid4())[:6].upper()
    sender['transactions'].append({
        'id': tid_s, 'type': 'debit', 'amount': amount,
        'desc': f'Transfer to {receiver["name"]} - {description}',
        'date': datetime.now().strftime('%Y-%m-%d %H:%M'),
        'balance_after': round(sender['balance'], 2)
    })

    # Credit to receiver
    receiver['balance'] += amount
    tid_r = 'T' + str(uuid.uuid4())[:6].upper()
    receiver['transactions'].append({
        'id': tid_r, 'type': 'credit', 'amount': amount,
        'desc': f'Transfer from {sender["name"]} - {description}',
        'date': datetime.now().strftime('%Y-%m-%d %H:%M'),
        'balance_after': round(receiver['balance'], 2)
    })

    save_data(data)
    return jsonify({'success': True, 'message': f'₹{amount:,.2f} transferred to {receiver["name"]} successfully!',
                    'new_balance': round(sender['balance'], 2)})

# ─── Transactions API ─────────────────────────────────────────────────────────
@app.route('/api/transactions', methods=['GET'])
@login_required
def get_transactions():
    user = find_user_by_id(session['user_id'])
    if not user:
        return jsonify({'success': False})
    txns = list(reversed(user['transactions']))
    return jsonify({'success': True, 'transactions': txns, 'total': len(txns)})

# ─── Loan APIs ────────────────────────────────────────────────────────────────
@app.route('/api/loan/apply', methods=['POST'])
@login_required
def apply_loan():
    body = request.json
    loan_type = body.get('loan_type')
    amount = float(body.get('amount', 0))
    tenure = int(body.get('tenure', 12))

    if amount <= 0:
        return jsonify({'success': False, 'message': 'Invalid amount'})

    rates = {'personal': 10.5, 'home': 8.5, 'car': 9.0, 'education': 7.5, 'business': 11.5}
    rate = rates.get(loan_type, 10.5)

    data = load_data()
    user = next((u for u in data['users'] if u['id'] == session['user_id']), None)
    if not user:
        return jsonify({'success': False, 'message': 'User not found'})

    if user['cibil_score'] < 650:
        return jsonify({'success': False, 'message': 'CIBIL score too low. Minimum 650 required.'})

    monthly_rate = rate / (12 * 100)
    emi = (amount * monthly_rate * (1 + monthly_rate)**tenure) / ((1 + monthly_rate)**tenure - 1)

    loan_id = 'LN' + str(uuid.uuid4())[:6].upper()
    loan = {
        'id': loan_id, 'type': loan_type, 'amount': amount,
        'tenure': tenure, 'rate': rate, 'emi': round(emi, 2),
        'status': 'approved' if user['cibil_score'] >= 700 else 'pending',
        'applied_on': datetime.now().strftime('%Y-%m-%d'),
        'total_payable': round(emi * tenure, 2)
    }
    user['loans'].append(loan)

    # Credit loan amount to balance if approved
    if loan['status'] == 'approved':
        user['balance'] += amount
        user['transactions'].append({
            'id': 'T' + str(uuid.uuid4())[:6].upper(),
            'type': 'credit', 'amount': amount,
            'desc': f'{loan_type.title()} Loan Disbursed - {loan_id}',
            'date': datetime.now().strftime('%Y-%m-%d'),
            'balance_after': round(user['balance'], 2)
        })

    save_data(data)
    return jsonify({'success': True, 'loan': loan,
                    'message': f'Loan {loan["status"].upper()}! EMI: ₹{emi:,.2f}/month'})

@app.route('/api/loan/list', methods=['GET'])
@login_required
def list_loans():
    user = find_user_by_id(session['user_id'])
    return jsonify({'success': True, 'loans': user.get('loans', [])})

# ─── CIBIL Score API ──────────────────────────────────────────────────────────
@app.route('/api/cibil', methods=['GET'])
@login_required
def get_cibil():
    user = find_user_by_id(session['user_id'])
    score = user['cibil_score']
    if score >= 800:
        rating, tip = 'Excellent', 'You qualify for the best loan rates!'
    elif score >= 750:
        rating, tip = 'Very Good', 'You have strong creditworthiness.'
    elif score >= 700:
        rating, tip = 'Good', 'You qualify for most loans.'
    elif score >= 650:
        rating, tip = 'Fair', 'Consider reducing your credit utilization.'
    else:
        rating, tip = 'Poor', 'Pay dues on time to improve your score.'

    factors = [
        {'factor': 'Payment History', 'impact': 'High', 'status': 'Good' if score > 700 else 'Needs Improvement'},
        {'factor': 'Credit Utilization', 'impact': 'High', 'status': 'Good' if score > 720 else 'Average'},
        {'factor': 'Credit Age', 'impact': 'Medium', 'status': 'Good'},
        {'factor': 'Credit Mix', 'impact': 'Medium', 'status': 'Average'},
        {'factor': 'New Inquiries', 'impact': 'Low', 'status': 'Good'},
    ]
    return jsonify({'success': True, 'score': score, 'rating': rating, 'tip': tip, 'factors': factors})

if __name__ == '__main__':
    app.run(debug=True, port=5000)
