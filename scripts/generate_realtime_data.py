#!/usr/bin/env python3
import sys
import os
import time
from datetime import datetime

sys.path.append(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from app import create_app, db
from app.models import Sensor, SensorReading
import random

def generate_hour_of_data():
    """Generate one hour of realistic data (120 readings over 1 hour)"""
    app = create_app()
    
    with app.app_context():
        sensors = Sensor.query.all()
        
        if not sensors:
            print("❌ No sensors found. Create sensors first.")
            return
        
        print(f"📊 Generating 1 hour of data for {len(sensors)} sensors...")
        
        for minute in range(60):  # 60 minutes
            for second_group in range(2):  # 2 readings per minute (every 30 seconds)
                for sensor in sensors:
                    # Generate realistic value based on sensor type and time
                    value = generate_sensor_value(sensor.sensor_type, minute)
                    
                    # Create timestamp for this reading
                    timestamp = datetime.utcnow() - timedelta(hours=1, minutes=60-minute, seconds=30*second_group)
                    
                    reading = SensorReading(
                        sensor_id=sensor.id,
                        value=value,
                        timestamp=timestamp
                    )
                    db.session.add(reading)
                
                db.session.commit()
            
            print(f"✅ Generated data for minute {minute + 1}/60")
        
        print(f"🎉 Generated 1 hour of realistic data for {len(sensors)} sensors!")

def generate_sensor_value(sensor_type, minute):
    """Generate realistic sensor value based on type and time"""
    hour_of_day = (datetime.now().hour - 1) % 24  # Simulate data from previous hour
    
    if sensor_type == 'temperature':
        # Temperature: cooler at night, warmer during day
        base_temp = 20 + 4 * math.sin(2 * math.pi * (hour_of_day - 6) / 24)
        noise = random.uniform(-0.5, 0.5)
        return round(base_temp + noise, 2)
    
    elif sensor_type == 'humidity':
        # Humidity: inverse of temperature pattern
        base_humidity = 50 + 15 * math.sin(2 * math.pi * (hour_of_day + 6) / 24)
        noise = random.uniform(-2, 2)
        return round(base_humidity + noise, 2)
    
    elif sensor_type == 'motion':
        # Motion: more likely during daytime
        if 7 <= hour_of_day <= 22:  # Daytime
            return 1 if random.random() < 0.3 else 0
        else:  # Nighttime
            return 1 if random.random() < 0.05 else 0
    
    else:
        # Generic sensor
        return round(random.uniform(0, 100), 2)

if __name__ == '__main__':
    generate_hour_of_data()