"""
Configuration module for OrderX.
Handles environment variables and application settings.
"""
import os
from dotenv import load_dotenv

load_dotenv()

class Config:
    """App configuration class."""
    SECRET_KEY = os.environ.get('SECRET_KEY') or 'orderx-super-secret-key-2024'
    DIALOGFLOW_PROJECT_ID = os.environ.get('DIALOGFLOW_PROJECT_ID') or 'your-project-id'
    GOOGLE_APPLICATION_CREDENTIALS = os.environ.get('GOOGLE_APPLICATION_CREDENTIALS') or 'serviceAccountKey.json'
    
    FIREBASE_CONFIG = {
        'apiKey': os.environ.get('FIREBASE_API_KEY'),
        'authDomain': os.environ.get('FIREBASE_AUTH_DOMAIN'),
        'projectId': os.environ.get('FIREBASE_PROJECT_ID'),
        'storageBucket': os.environ.get('FIREBASE_STORAGE_BUCKET'),
        'messagingSenderId': os.environ.get('FIREBASE_MESSAGING_SENDER_ID'),
        'appId': os.environ.get('FIREBASE_APP_ID'),
        'measurementId': os.environ.get('FIREBASE_MEASUREMENT_ID')
    }
    
    # Disable debug mode in production (Vercel)
    DEBUG = os.environ.get('VERCEL_ENV') != 'production'
