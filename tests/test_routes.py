import unittest
import json
from app import create_app, db
from app.models import User, Sensor
from config import TestingConfig

class RoutesTestCase(unittest.TestCase):
    def setUp(self):
        self.app = create_app(TestingConfig)
        self.app_context = self.app.app_context()
        self.app_context.push()
        db.create_all()
        
        self.client = self.app.test_client()
        
        # Create test user
        self.user = User(username='testuser', email='test@example.com')
        self.user.set_password('password123')
        db.session.add(self.user)
        db.session.commit()
    
    def tearDown(self):
        db.session.remove()
        db.drop_all()
        self.app_context.pop()
    
    def login(self):
        return self.client.post('/auth/login', data=dict(
            email='test@example.com',
            password='password123'
        ), follow_redirects=True)
    
    def test_index_redirects_when_not_logged_in(self):
        response = self.client.get('/')
        self.assertEqual(response.status_code, 302)  # Redirect to login
    
    def test_sensor_creation(self):
        self.login()
        
        sensor_data = {
            'name': 'Test Sensor',
            'sensor_type': 'temperature',
            'location': 'Test Location',
            'description': 'Test Description'
        }
        
        response = self.client.post('/api/sensors', 
            data=json.dumps(sensor_data),
            content_type='application/json'
        )
        
        self.assertEqual(response.status_code, 201)
        
        data = json.loads(response.data)
        self.assertEqual(data['name'], 'Test Sensor')
        self.assertEqual(data['sensor_type'], 'temperature')
        self.assertIn('api_key', data)
    
    def test_sensor_reading_submission(self):
        # Create a sensor first
        sensor = Sensor(
            name='Test Sensor',
            sensor_type='temperature',
            user_id=self.user.id,
            api_key='test-api-key-123'
        )
        db.session.add(sensor)
        db.session.commit()
        
        reading_data = {
            'value': 25.5,
            'metadata': {'battery': 85}
        }
        
        response = self.client.post(f'/api/sensors/{sensor.id}/readings',
            data=json.dumps(reading_data),
            content_type='application/json',
            headers={'X-API-Key': 'test-api-key-123'}
        )
        
        self.assertEqual(response.status_code, 201)
        
        data = json.loads(response.data)
        self.assertEqual(data['value'], 25.5)
        self.assertEqual(data['metadata']['battery'], 85)
    
    def test_invalid_api_key_rejected(self):
        sensor = Sensor(
            name='Test Sensor',
            sensor_type='temperature',
            user_id=self.user.id,
            api_key='valid-key'
        )
        db.session.add(sensor)
        db.session.commit()
        
        reading_data = {'value': 25.5}
        
        response = self.client.post(f'/api/sensors/{sensor.id}/readings',
            data=json.dumps(reading_data),
            content_type='application/json',
            headers={'X-API-Key': 'invalid-key'}
        )
        
        self.assertEqual(response.status_code, 401)

if __name__ == '__main__':
    unittest.main()