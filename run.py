#!/usr/bin/env python3
"""
Main application entry point for the IoT Dashboard.

This file starts the Flask application with SocketIO support
for real-time WebSocket communication.
"""
import os
from dotenv import load_dotenv

# Load environment variables BEFORE creating the app
load_dotenv()

from app import create_app, socketio
import os

# Create the application instance
app = create_app()

if __name__ == '__main__':
    # Get port from environment variable or default to 5000
    port = int(os.environ.get('PORT', 5000))
    
    # Run the application with SocketIO support
    print(f"Starting IoT Dashboard on http://127.0.0.1:{port}")
    print(f"Access your dashboard at: http://localhost:{port}")
    socketio.run(app, host='127.0.0.1', port=port, debug=app.debug)