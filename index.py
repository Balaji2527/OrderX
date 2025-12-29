"""
Vercel Serverless Entry Point for OrderX Flask Application
This file serves as the WSGI entry point for Vercel's Python runtime.
"""
import sys
import os

# Add the backend directory to Python path
sys.path.insert(0, os.path.join(os.path.dirname(__file__), 'backend'))

# Import the Flask app
from app import app

# Vercel serverless function handler
# This is what Vercel will call to handle requests
def handler(request, response):
    """Handle incoming requests via Vercel serverless function."""
    return app(request, response)

# For local development
if __name__ == '__main__':
    app.run(debug=True, port=5000)
