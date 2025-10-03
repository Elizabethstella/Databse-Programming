import unittest
from app import create_app, db
from app.models import User, Sensor, SensorReading
from config import TestingConfig

class ModelTestCase(unittest.TestCase):
    def setUp(self):
        self.app = create_app(TestingConfig)
        self.app_context = self.app.app_context()
        self.app_context.push()
        db.create_all()
    
    def tearDown(self):
        db.session.remove()
        db.drop_all()
        self.app_context.pop()
    
    def test_user_creation(self):
        user = User(username='testuser', email='test@example.com')
        user.set_password('password123')
        db.session.add(user)
        db.session.commit()
        
        self.assertIsNotNone(user.id)
        self.assertTrue(user.check_password('password123'))
        self.assertFalse(user.check_password('wrongpassword'))
    
    def test_sensor_creation(self):
        user = User(username='testuser', email='test@example.com')
        user.set_password('password123')
        db.session.add(user)
        db.session.commit()
        
        sensor = Sensor(
            name='Test Sensor',
            sensor_type='temperature',
            location='Room 101',
            user_id=user.id,
            api_key='test-api-key'
        )
        db.session.add(sensor)
        db.session.commit()
        
        self.assertIsNotNone(sensor.id)
        self.assertEqual(sensor.owner, user)

if __name__ == '__main__':
    unittest.main()import unittest
import os
from app import create_app, db
from app.models import User, Sensor, SensorReading, Alert
from config import TestingConfig

class ModelTestCase(unittest.TestCase):
    def setUp(self):
        self.app = create_app(TestingConfig)
        self.app_context = self.app.app_context()
        self.app_context.push()
        db.create_all()
    
    def tearDown(self):
        db.session.remove()
        db.drop_all()
        self.app_context.pop()
    
    def test_user_creation(self):
        user = User(username='testuser', email='test@example.com')
        user.set_password('password123')
        db.session.add(user)
        db.session.commit()
        
        self.assertIsNotNone(user.id)
        self.assertTrue(user.check_password('password123'))
        self.assertFalse(user.check_password('wrongpassword'))
        self.assertEqual(user.username, 'testuser')
        self.assertEqual(user.email, 'test@example.com')
    
    def test_sensor_creation(self):
        user = User(username='testuser', email='test@example.com')
        user.set_password('password123')
        db.session.add(user)
        db.session.commit()
        
        sensor = Sensor(
            name='Test Sensor',
            sensor_type='temperature',
            location='Room 101',
            user_id=user.id,
            api_key='test-api-key-123'
        )
        db.session.add(sensor)
        db.session.commit()
        
        self.assertIsNotNone(sensor.id)
        self.assertEqual(sensor.name, 'Test Sensor')
        self.assertEqual(sensor.sensor_type, 'temperature')
        self.assertEqual(sensor.owner, user)
        self.assertTrue(sensor.is_active)
    
    def test_sensor_reading_creation(self):
        user = User(username='testuser', email='test@example.com')
        user.set_password('password123')
        db.session.add(user)
        
        sensor = Sensor(
            name='Test Sensor',
            sensor_type='temperature',
            user_id=user.id,
            api_key='test-api-key'
        )
        db.session.add(sensor)
        db.session.commit()
        
        reading = SensorReading(
            sensor_id=sensor.id,
            value=25.5,
            metadata={'battery': 85}
        )
        db.session.add(reading)
        db.session.commit()
        
        self.assertIsNotNone(reading.id)
        self.assertEqual(reading.value, 25.5)
        self.assertEqual(reading.sensor, sensor)
        self.assertIsNotNone(reading.timestamp)
    
    def test_alert_creation(self):
        user = User(username='testuser', email='test@example.com')
        user.set_password('password123')
        db.session.add(user)
        
        sensor = Sensor(
            name='Test Sensor',
            sensor_type='temperature',
            user_id=user.id,
            api_key='test-api-key'
        )
        db.session.add(sensor)
        db.session.commit()
        
        alert = Alert(
            sensor_id=sensor.id,
            user_id=user.id,
            message='Temperature threshold exceeded',
            alert_type='threshold',
            severity='high',
            triggered_value=35.0
        )
        db.session.add(alert)
        db.session.commit()
        
        self.assertIsNotNone(alert.id)
        self.assertEqual(alert.message, 'Temperature threshold exceeded')
        self.assertEqual(alert.severity, 'high')
        self.assertFalse(alert.is_read)
        self.assertEqual(alert.user, user)
        self.assertEqual(alert.sensor, sensor)

if __name__ == '__main__':
    unittest.main()