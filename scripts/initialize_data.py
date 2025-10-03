#!/usr/bin/env python3
import sys
import os
sys.path.append(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from app import create_app, db
from app.services.sensor_data_generator import SensorDataGenerator

def main():
    app = create_app()
    
    with app.app_context():
        print("🚀 Initializing sensor data...")
        
        from app.models import Sensor
        sensor_count = Sensor.query.count()
        print(f"📡 Found {sensor_count} sensors")
        
        if sensor_count == 0:
            print("❌ No sensors found. Please create sensors first.")
            return
        
        result = SensorDataGenerator.initialize_all_sensors_data()
        print(f"✅ {result}")
        
        from app.models import SensorReading
        reading_count = SensorReading.query.count()
        print(f"📊 Total sensor readings in database: {reading_count}")

if __name__ == '__main__':
    main()