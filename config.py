import os
from dotenv import load_dotenv

load_dotenv()

class Config:
    SECRET_KEY = os.environ.get('SECRET_KEY') or 'dev-secret-key-change-in-production'
    
    # Saxo OpenAPI Configuration
    SAXO_APP_KEY = os.environ.get('SAXO_APP_KEY')
    SAXO_APP_SECRET = os.environ.get('SAXO_APP_SECRET')
    SAXO_AUTH_URL = os.environ.get('SAXO_AUTH_URL', 'https://sim.logonvalidation.net')
    SAXO_API_URL = os.environ.get('SAXO_API_URL', 'https://gateway.saxobank.com/sim/openapi')
    SAXO_REDIRECT_URI = os.environ.get('SAXO_REDIRECT_URI', 'http://localhost:5000/callback')
    
    # Session Configuration
    SESSION_TYPE = 'filesystem'
    PERMANENT_SESSION_LIFETIME = 3600
