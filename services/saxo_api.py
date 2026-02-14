import requests
import json
from datetime import datetime, timedelta

class SaxoAPI:
    def __init__(self, config):
        self.app_key = config.SAXO_APP_KEY
        self.app_secret = config.SAXO_APP_SECRET
        self.auth_url = config.SAXO_AUTH_URL
        self.api_url = config.SAXO_API_URL
        self.redirect_uri = config.SAXO_REDIRECT_URI
        self.access_token = None
        self.refresh_token = None
        
    def get_authorization_url(self):
        """Generate OAuth authorization URL"""
        auth_endpoint = f"{self.auth_url}/authorize"
        params = {
            'response_type': 'code',
            'client_id': self.app_key,
            'redirect_uri': self.redirect_uri,
            'state': 'random_state_string'
        }
        url = f"{auth_endpoint}?{'&'.join([f'{k}={v}' for k, v in params.items()])}"
        return url
    
    def exchange_code_for_token(self, code):
        """Exchange authorization code for access token"""
        token_endpoint = f"{self.auth_url}/token"
        data = {
            'grant_type': 'authorization_code',
            'code': code,
            'redirect_uri': self.redirect_uri,
            'client_id': self.app_key,
            'client_secret': self.app_secret
        }
        
        response = requests.post(token_endpoint, data=data)
        if response.status_code == 200:
            token_data = response.json()
            self.access_token = token_data.get('access_token')
            self.refresh_token = token_data.get('refresh_token')
            return token_data
        return None
    
    def refresh_access_token(self):
        """Refresh the access token"""
        token_endpoint = f"{self.auth_url}/token"
        data = {
            'grant_type': 'refresh_token',
            'refresh_token': self.refresh_token,
            'client_id': self.app_key,
            'client_secret': self.app_secret
        }
        
        response = requests.post(token_endpoint, data=data)
        if response.status_code == 200:
            token_data = response.json()
            self.access_token = token_data.get('access_token')
            return token_data
        return None
    
    def _make_request(self, method, endpoint, params=None, data=None):
        """Make authenticated API request"""
        headers = {
            'Authorization': f'Bearer {self.access_token}',
            'Content-Type': 'application/json'
        }
        
        url = f"{self.api_url}/{endpoint}"
        
        if method == 'GET':
            response = requests.get(url, headers=headers, params=params)
        elif method == 'POST':
            response = requests.post(url, headers=headers, json=data)
        elif method == 'DELETE':
            response = requests.delete(url, headers=headers, params=params)
        else:
            raise ValueError(f"Unsupported method: {method}")
        
        return response
    
    def get_account_info(self):
        """Get account information"""
        response = self._make_request('GET', 'port/v1/accounts/me')
        if response.status_code == 200:
            return response.json()
        return None
    
    def get_balance(self, account_key):
        """Get account balance"""
        response = self._make_request('GET', f'port/v1/balances?ClientKey={account_key}')
        if response.status_code == 200:
            return response.json()
        return None
    
    def get_forex_prices(self, uic, asset_type='FxSpot'):
        """Get current forex prices"""
        params = {
            'Uic': uic,
            'AssetType': asset_type
        }
        response = self._make_request('GET', 'trade/v1/infoprices', params=params)
        if response.status_code == 200:
            return response.json()
        return None
    
    def search_instruments(self, keywords, asset_types='FxSpot'):
        """Search for forex instruments"""
        params = {
            'Keywords': keywords,
            'AssetTypes': asset_types,
            'limit': 25
        }
        response = self._make_request('GET', 'ref/v1/instruments', params=params)
        if response.status_code == 200:
            return response.json()
        return None
    
    def place_order(self, account_key, uic, asset_type, amount, order_type='Market', 
                   buy_sell='Buy', order_price=None):
        """Place a forex order"""
        order_data = {
            'AccountKey': account_key,
            'Uic': uic,
            'AssetType': asset_type,
            'Amount': amount,
            'BuySell': buy_sell,
            'OrderType': order_type
        }
        
        if order_type == 'Limit' and order_price:
            order_data['OrderPrice'] = order_price
        
        response = self._make_request('POST', 'trade/v2/orders', data=order_data)
        if response.status_code in [200, 201]:
            return response.json()
        return {'error': response.text, 'status_code': response.status_code}
    
    def get_positions(self, account_key):
        """Get open positions"""
        params = {'ClientKey': account_key}
        response = self._make_request('GET', 'port/v1/positions/me', params=params)
        if response.status_code == 200:
            return response.json()
        return None
    
    def close_position(self, position_id):
        """Close a position"""
        response = self._make_request('DELETE', f'trade/v1/positions/{position_id}')
        if response.status_code in [200, 204]:
            return {'success': True}
        return {'error': response.text, 'status_code': response.status_code}
    
    def get_orders(self, account_key):
        """Get active orders"""
        params = {'ClientKey': account_key}
        response = self._make_request('GET', 'port/v1/orders/me', params=params)
        if response.status_code == 200:
            return response.json()
        return None
