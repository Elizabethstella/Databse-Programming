import threading
import time
import random
import math
from datetime import datetime, timedelta
from app import db
from app.models import Sensor, SensorReading

class RealTimeSimulator:
    def __init__(self, app):
        self.is_running = False
        self.thread = None
        self.sensor_patterns = {}
        self.app = app  # Use the existing app instance
    
    def start(self):
        """Start the real-time data simulation"""
        if self.is_running:
            return
        
        self.is_running = True
        self.thread = threading.Thread(target=self._simulate_data, daemon=True)
        self.thread.start()
        print("🚀 Real-time sensor data simulation started!")
    
    def stop(self):
        """Stop the simulation"""
        self.is_running = False
        if self.thread:
            self.thread.join()
        print("❌ Real-time sensor data simulation stopped")
    
    def _initialize_sensor_patterns(self, sensors):
        """Initialize realistic patterns for each sensor"""
        for sensor in sensors:
            if sensor.sensor_type == 'temperature':
                self.sensor_patterns[sensor.id] = {
                    'base_value': random.uniform(20.0, 24.0),
                    'daily_variation': random.uniform(1.0, 3.0),
                    'noise_level': 0.5,
                }
            elif sensor.sensor_type == 'humidity':
                self.sensor_patterns[sensor.id] = {
                    'base_value': random.uniform(40.0, 60.0),
                    'daily_variation': random.uniform(5.0, 15.0),
                    'noise_level': 2.0,
                }
            elif sensor.sensor_type == 'motion':
                self.sensor_patterns[sensor.id] = {
                    'activity_probability': random.uniform(0.05, 0.2),
                }
            else:
                self.sensor_patterns[sensor.id] = {
                    'base_value': random.uniform(0, 100),
                    'daily_variation': random.uniform(5.0, 20.0),
                    'noise_level': 1.0,
                }
    
    def _generate_realistic_value(self, sensor_id, sensor_type):
        """Generate realistic sensor value based on type and time"""
        pattern = self.sensor_patterns.get(sensor_id)
        if not pattern:
            return random.uniform(0, 100)
        
        current_hour = datetime.now().hour
        
        if sensor_type == 'temperature':
            daily_cycle = pattern['daily_variation'] * math.sin(2 * math.pi * (current_hour - 6) / 24)
            noise = random.uniform(-pattern['noise_level'], pattern['noise_level'])
            value = pattern['base_value'] + daily_cycle + noise
            return max(15.0, min(35.0, round(value, 2)))
            
        elif sensor_type == 'humidity':
            daily_cycle = pattern['daily_variation'] * math.sin(2 * math.pi * (current_hour + 6) / 24)
            noise = random.uniform(-pattern['noise_level'], pattern['noise_level'])
            value = pattern['base_value'] + daily_cycle + noise
            return max(20.0, min(90.0, round(value, 2)))
            
        elif sensor_type == 'motion':
            hour_factor = 1.0 if 7 <= current_hour <= 22 else 0.3
            probability = pattern['activity_probability'] * hour_factor
            if 7 <= current_hour <= 9 or 17 <= current_hour <= 19:
                probability *= 1.5
            return 1 if random.random() < probability else 0
            
        else:
            noise = random.uniform(-pattern['noise_level'], pattern['noise_level'])
            value = pattern['base_value'] + noise
            return max(0, round(value, 2))
    
    def _simulate_data(self):
        """Main simulation loop"""
        with self.app.app_context():  # Use the existing app context
            # Initialize with current sensors
            sensors = Sensor.query.all()
            self._initialize_sensor_patterns(sensors)
            
            while self.is_running:
                try:
                    # Refresh sensor list
                    sensors = Sensor.query.all()
                    
                    for sensor in sensors:
                        # Generate realistic reading
                        value = self._generate_realistic_value(sensor.id, sensor.sensor_type)
                        
                        # Create reading
                        reading = SensorReading(
                            sensor_id=sensor.id,
                            value=value,
                            timestamp=datetime.utcnow()
                        )
                        db.session.add(reading)
                    
                    db.session.commit()
                    
                    print(f"📊 Generated real-time readings for {len(sensors)} sensors at {datetime.utcnow().strftime('%H:%M:%S')}")
                    
                    time.sleep(30)  # Wait 30 seconds
                    
                except Exception as e:
                    print(f"❌ Error in real-time simulator: {e}")
                    time.sleep(10)

# Global instance will be set in app factory
real_time_simulator = None