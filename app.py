from flask import Flask, render_template, request, redirect, url_for, session, jsonify
from flask_session import Session
from config import Config
from services.saxo_api import SaxoAPI
import os

app = Flask(__name__)
app.config.from_object(Config)
Session(app)

saxo_api = SaxoAPI(app.config)

@app.route('/')
def index():
    """Home page"""
    if 'access_token' in session:
        return redirect(url_for('dashboard'))
    return render_template('index.html')

@app.route('/login')
def login():
    """Redirect to Saxo OAuth login"""
    auth_url = saxo_api.get_authorization_url()
    return redirect(auth_url)

@app.route('/callback')
def callback():
    """OAuth callback handler"""
    code = request.args.get('code')
    error = request.args.get('error')
    
    if error:
        return f"Authentication error: {error}", 400
    
    if code:
        token_data = saxo_api.exchange_code_for_token(code)
        if token_data:
            session['access_token'] = token_data.get('access_token')
            session['refresh_token'] = token_data.get('refresh_token')
            saxo_api.access_token = token_data.get('access_token')
            saxo_api.refresh_token = token_data.get('refresh_token')
            return redirect(url_for('dashboard'))
    
    return "Failed to authenticate", 400

@app.route('/logout')
def logout():
    """Logout user"""
    session.clear()
    return redirect(url_for('index'))

@app.route('/dashboard')
def dashboard():
    """Trading dashboard"""
    if 'access_token' not in session:
        return redirect(url_for('login'))
    
    saxo_api.access_token = session.get('access_token')
    return render_template('dashboard.html')

@app.route('/api/account')
def get_account():
    """API endpoint to get account info"""
    if 'access_token' not in session:
        return jsonify({'error': 'Not authenticated'}), 401
    
    saxo_api.access_token = session.get('access_token')
    account_info = saxo_api.get_account_info()
    
    if account_info:
        return jsonify(account_info)
    return jsonify({'error': 'Failed to fetch account info'}), 500

@app.route('/api/balance')
def get_balance():
    """API endpoint to get account balance"""
    if 'access_token' not in session:
        return jsonify({'error': 'Not authenticated'}), 401
    
    account_key = request.args.get('account_key')
    if not account_key:
        return jsonify({'error': 'Account key required'}), 400
    
    saxo_api.access_token = session.get('access_token')
    balance = saxo_api.get_balance(account_key)
    
    if balance:
        return jsonify(balance)
    return jsonify({'error': 'Failed to fetch balance'}), 500

@app.route('/api/search')
def search_instruments():
    """API endpoint to search instruments"""
    if 'access_token' not in session:
        return jsonify({'error': 'Not authenticated'}), 401
    
    keywords = request.args.get('keywords', '')
    saxo_api.access_token = session.get('access_token')
    results = saxo_api.search_instruments(keywords)
    
    if results:
        return jsonify(results)
    return jsonify({'error': 'Search failed'}), 500

@app.route('/api/prices')
def get_prices():
    """API endpoint to get forex prices"""
    if 'access_token' not in session:
        return jsonify({'error': 'Not authenticated'}), 401
    
    uic = request.args.get('uic')
    if not uic:
        return jsonify({'error': 'UIC required'}), 400
    
    saxo_api.access_token = session.get('access_token')
    prices = saxo_api.get_forex_prices(uic)
    
    if prices:
        return jsonify(prices)
    return jsonify({'error': 'Failed to fetch prices'}), 500

@app.route('/api/order', methods=['POST'])
def place_order():
    """API endpoint to place an order"""
    if 'access_token' not in session:
        return jsonify({'error': 'Not authenticated'}), 401
    
    data = request.json
    required_fields = ['account_key', 'uic', 'asset_type', 'amount', 'buy_sell']
    
    if not all(field in data for field in required_fields):
        return jsonify({'error': 'Missing required fields'}), 400
    
    saxo_api.access_token = session.get('access_token')
    result = saxo_api.place_order(
        account_key=data['account_key'],
        uic=data['uic'],
        asset_type=data['asset_type'],
        amount=data['amount'],
        buy_sell=data['buy_sell'],
        order_type=data.get('order_type', 'Market'),
        order_price=data.get('order_price')
    )
    
    return jsonify(result)

@app.route('/api/positions')
def get_positions():
    """API endpoint to get positions"""
    if 'access_token' not in session:
        return jsonify({'error': 'Not authenticated'}), 401
    
    account_key = request.args.get('account_key')
    if not account_key:
        return jsonify({'error': 'Account key required'}), 400
    
    saxo_api.access_token = session.get('access_token')
    positions = saxo_api.get_positions(account_key)
    
    if positions:
        return jsonify(positions)
    return jsonify({'error': 'Failed to fetch positions'}), 500

@app.route('/api/orders')
def get_orders():
    """API endpoint to get orders"""
    if 'access_token' not in session:
        return jsonify({'error': 'Not authenticated'}), 401
    
    account_key = request.args.get('account_key')
    if not account_key:
        return jsonify({'error': 'Account key required'}), 400
    
    saxo_api.access_token = session.get('access_token')
    orders = saxo_api.get_orders(account_key)
    
    if orders:
        return jsonify(orders)
    return jsonify({'error': 'Failed to fetch orders'}), 500

@app.route('/api/position/<position_id>', methods=['DELETE'])
def close_position(position_id):
    """API endpoint to close a position"""
    if 'access_token' not in session:
        return jsonify({'error': 'Not authenticated'}), 401
    
    saxo_api.access_token = session.get('access_token')
    result = saxo_api.close_position(position_id)
    
    return jsonify(result)

if __name__ == '__main__':
    app.run(debug=True, port=5000)
