from app.models import db, SensorReading
from datetime import datetime, timedelta
import random

class SensorDataGenerator:
    @staticmethod
    def generate_historical_data(sensor_id, days=7, interval_minutes=5):
        """Generate historical data for a sensor"""
        from app.models import Sensor
        
        end_time = datetime.utcnow()
        start_time = end_time - timedelta(days=days)
        
        current_time = start_time
        base_value = random.uniform(18.0, 26.0)
        
        while current_time <= end_time:
            value = base_value + random.uniform(-2.0, 2.0)
            value = round(max(15.0, min(35.0, value)), 2)
            
            reading = SensorReading(
                sensor_id=sensor_id,
                value=value,
                timestamp=current_time
            )
            db.session.add(reading)
            
            current_time += timedelta(minutes=interval_minutes)
        
        db.session.commit()
        
        # Update the sensor's last_reading timestamp
        sensor = Sensor.query.get(sensor_id)
        if sensor:
            sensor.update_last_reading()
        
        return f"Generated historical data for sensor {sensor_id}"
    @staticmethod
    def initialize_all_sensors_data():
        """Generate data for all existing sensors"""
        from app.models import Sensor
        
        sensors = Sensor.query.all()
        
        if not sensors:
            print("❌ No sensors found. Create sensors first.")
            return
        
        for sensor in sensors:
            print(f"📊 Generating data for sensor {sensor.id} ({sensor.name})...")
            SensorDataGenerator.generate_historical_data(sensor.id, days=7)
            print(f"✅ Generated data for sensor {sensor.id}")
        
        return f"Generated data for {len(sensors)} sensors"