"""
Test package for IoT Dashboard application.

This package contains unit and integration tests for the application:
- test_models.py: Database model tests and ORM functionality
- test_routes.py: API endpoint tests and route functionality  
- test_services.py: Business logic tests for service classes

The tests use an in-memory SQLite database for isolation and speed.
"""

import os
import sys

# Add the app directory to the Python path for imports
sys.path.insert(0, os.path.abspath(os.path.join(os.path.dirname(__file__), '..')))