# check_database.py
from app import create_app, db
from app.models import User, Sensor, SensorReading, Alert, Threshold, Dashboard

app = create_app()

with app.app_context():
    try:
        # Get database info
        inspector = db.inspect(db.engine)
        tables = inspector.get_table_names()
        
        print("📊 Database Status Report")
        print("=" * 50)
        print(f"Database URL: {db.engine.url}")
        print(f"Tables found: {len(tables)}")
        
        for table in tables:
            columns = inspector.get_columns(table)
            print(f"\n📋 Table: {table}")
            for col in columns:
                print(f"   - {col['name']} ({col['type']})")
        
        # Check if we can create a test user
        print("\n🧪 Testing CRUD Operations...")
        test_user = User.query.filter_by(email='test@test.com').first()
        if not test_user:
            test_user = User(username='testuser', email='test@test.com')
            test_user.set_password('test123')
            db.session.add(test_user)
            db.session.commit()
            print("✅ Created test user successfully!")
        else:
            print("✅ Test user already exists!")
            
        user_count = User.query.count()
        print(f"Total users: {user_count}")
        
    except Exception as e:
        print(f"❌ Error: {e}")