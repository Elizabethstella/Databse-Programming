# test_connection_fixed.py
import os
from dotenv import load_dotenv

# Load environment variables first
load_dotenv()

from app import create_app, db
from sqlalchemy import text  # Import text for SQL expressions

app = create_app()

with app.app_context():
    try:
        print("🔌 Testing Database Connection...")
        print(f"Database URL: {app.config['SQLALCHEMY_DATABASE_URI']}")
        
        # Test connection with proper text() wrapper
        db.session.execute(text('SELECT 1'))
        print("✅ Database connection successful!")
        
        # Check tables
        inspector = db.inspect(db.engine)
        tables = inspector.get_table_names()
        print(f"✅ Tables found: {len(tables)}")
        
        for table in tables:
            print(f"   - {table}")
        
        if not tables:
            print("🔄 No tables found. Creating tables...")
            db.create_all()
            tables = db.inspect(db.engine).get_table_names()
            print(f"✅ Tables created: {tables}")
        else:
            print("✅ Tables already exist!")
            
    except Exception as e:
        print(f"❌ Error: {e}")
        import traceback
        traceback.print_exc()