"""
Firebase Admin SDK Configuration.
Initializes the Firebase app and provides access to Firestore and Auth services.
"""
import os
import firebase_admin
from firebase_admin import credentials, firestore, auth

# Initialize Firebase Admin SDK
def initialize_firebase():
    """Initialize Firebase Admin SDK with service account credentials."""
    try:
        # Check if already initialized
        firebase_admin.get_app()
    except ValueError:
        # Not initialized, so initialize now
        # Calculate path relative to backend directory
        base_dir = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
        cred_path = os.path.join(base_dir, 'database', 'serviceAccountKey.json')
        
        if not os.path.exists(cred_path):
            cred_path = os.environ.get('FIREBASE_CREDENTIALS_PATH', 'serviceAccountKey.json')
        
        if os.path.exists(cred_path):
            cred = credentials.Certificate(cred_path)
            firebase_admin.initialize_app(cred)
            print("Firebase initialized with service account")
        else:
            # Initialize without credentials for demo mode
            # In demo mode, we'll use mock data
            print("Firebase credentials not found. Running in DEMO MODE with mock data.")
            return None
    
    return firestore.client()

# Get Firestore client
db = None

def get_db():
    """Get Firestore database client."""
    global db
    if db is None:
        db = initialize_firebase()
    return db

def get_auth():
    """Get Firebase Auth instance."""
    return auth
