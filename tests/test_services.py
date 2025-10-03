import unittest
from datetime import datetime, timedelta
from app import create_app, db
from app.models import User, Sensor, SensorReading, Threshold, Alert
from app.services.alert_service import AlertService
from app.services.data_aggregation import DataAggregationService
from config import TestingConfig

class ServicesTestCase(unittest.TestCase):
    def setUp(self):
        self.app = create_app(TestingConfig)
        self.app_context = self.app.app_context()
        self.app_context.push()
        db.create_all()
        
        # Create test data
        self.user = User(username='testuser', email='test@example.com')
        self.user.set_password('password123')
        db.session.add(self.user)
        
        self.sensor = Sensor(
            name='Test Sensor',
            sensor_type='temperature',
            user_id=self.user.id,
            api_key='test-api-key'
        )
        db.session.add(self.sensor)
        
        # Create threshold
        self.threshold = Threshold(
            sensor_id=self.sensor.id,
            min_value=20.0,
            max_value=30.0,
            alert_message='Temperature out of range'
        )
        db.session.add(self.threshold)
        
        db.session.commit()
    
    def tearDown(self):
        db.session.remove()
        db.drop_all()
        self.app_context.pop()
    
    def test_threshold_alert_triggering(self):
        # Create reading that should trigger alert (below min)
        reading = SensorReading(
            sensor_id=self.sensor.id,
            value=18.5  # Below min threshold of 20.0
        )
        
        alerts = AlertService.check_thresholds(reading)
        
        self.assertEqual(len(alerts), 1)
        self.assertEqual(alerts[0].alert_type, 'threshold')
        self.assertEqual(alerts[0].triggered_value, 18.5)
    
    def test_no_alert_within_threshold(self):
        # Create reading within threshold
        reading = SensorReading(
            sensor_id=self.sensor.id,
            value=25.0  # Within 20-30 range
        )
        
        alerts = AlertService.check_thresholds(reading)
        
        self.assertEqual(len(alerts), 0)
    
    def test_sensor_health_check(self):
        # Make sensor appear offline (no recent readings)
        self.sensor.last_reading_at = datetime.utcnow() - timedelta(minutes=15)
        db.session.commit()
        
        alerts = AlertService.check_sensor_health()
        
        # Should find our offline sensor
        offline_alerts = [a for a in alerts if a.sensor_id == self.sensor.id]
        self.assertGreater(len(offline_alerts), 0)
        self.assertEqual(offline_alerts[0].alert_type, 'offline')
    
    def test_data_aggregation(self):
        # Create some test readings
        for i in range(10):
            reading = SensorReading(
                sensor_id=self.sensor.id,
                value=20 + i,
                timestamp=datetime.utcnow() - timedelta(hours=i)
            )
            db.session.add(reading)
        db.session.commit()
        
        # Test getting aggregated data
        data = DataAggregationService.get_aggregated_readings(
            self.sensor.id, '24h'
        )
        
        self.assertEqual(len(data), 10)
        
        # Test statistics calculation
        stats = DataAggregationService.get_sensor_statistics(self.sensor.id, days=1)
        
        self.assertIsNotNone(stats)
        self.assertEqual(stats['count'], 10)
        self.assertAlmostEqual(stats['average'], 24.5)  # Average of 20-29
        self.assertEqual(stats['min'], 20.0)
        self.assertEqual(stats['max'], 29.0)

if __name__ == '__main__':
    unittest.main()