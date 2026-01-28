from django.test import TestCase, Client
from django.contrib.auth.models import User
from api.models import Project, Analysis
import json


class AuthenticationTests(TestCase):
    """Test authentication endpoints"""
    
    def setUp(self):
        self.client = Client()
        
    def test_signup(self):
        """Test user registration"""
        response = self.client.post('/api/auth/signup', 
            data=json.dumps({
                'name': 'Test User',
                'email': 'test@example.com',
                'password': 'testpass123'
            }),
            content_type='application/json'
        )
        
        self.assertEqual(response.status_code, 201)
        data = response.json()
        self.assertTrue(data['success'])
        self.assertIn('token', data)
        self.assertIn('user', data)
        
    def test_login(self):
        """Test user login"""
        # Create user
        User.objects.create_user(
            username='test@example.com',
            email='test@example.com',
            password='testpass123',
            first_name='Test User'
        )
        
        # Login
        response = self.client.post('/api/auth/login',
            data=json.dumps({
                'email': 'test@example.com',
                'password': 'testpass123'
            }),
            content_type='application/json'
        )
        
        self.assertEqual(response.status_code, 200)
        data = response.json()
        self.assertTrue(data['success'])
        self.assertIn('token', data)
        
    def test_login_invalid(self):
        """Test login with invalid credentials"""
        response = self.client.post('/api/auth/login',
            data=json.dumps({
                'email': 'wrong@example.com',
                'password': 'wrongpass'
            }),
            content_type='application/json'
        )
        
        self.assertEqual(response.status_code, 401)
        data = response.json()
        self.assertFalse(data['success'])


class ProjectTests(TestCase):
    """Test project management endpoints"""
    
    def setUp(self):
        self.client = Client()
        self.user = User.objects.create_user(
            username='test@example.com',
            email='test@example.com',
            password='testpass123'
        )
        
    def test_create_project(self):
        """Test project creation"""
        response = self.client.post('/api/projects',
            data=json.dumps({
                'name': 'Test Forest',
                'location': 'Amazon'
            }),
            content_type='application/json',
            HTTP_X_USER_ID=str(self.user.id)
        )
        
        self.assertEqual(response.status_code, 201)
        data = response.json()
        self.assertTrue(data['success'])
        self.assertIn('data', data)
        
    def test_get_projects(self):
        """Test getting user projects"""
        # Create a project
        Project.objects.create(
            id='project_test_1',
            user=self.user,
            name='Test Project',
            location='Brazil'
        )
        
        response = self.client.get('/api/projects',
            HTTP_X_USER_ID=str(self.user.id)
        )
        
        self.assertEqual(response.status_code, 200)
        data = response.json()
        self.assertTrue(data['success'])
        self.assertEqual(len(data['data']), 1)
        
    def test_delete_project(self):
        """Test project deletion"""
        project = Project.objects.create(
            id='project_test_2',
            user=self.user,
            name='Test Project',
            location='Brazil'
        )
        
        response = self.client.delete(
            f'/api/projects/{project.id}',
            HTTP_X_USER_ID=str(self.user.id)
        )
        
        self.assertEqual(response.status_code, 200)
        data = response.json()
        self.assertTrue(data['success'])
        
        # Verify deleted
        self.assertFalse(Project.objects.filter(id=project.id).exists())


class AnalysisTests(TestCase):
    """Test analysis endpoints"""
    
    def setUp(self):
        self.client = Client()
        self.user = User.objects.create_user(
            username='test@example.com',
            email='test@example.com',
            password='testpass123'
        )
        self.project = Project.objects.create(
            id='project_test_3',
            user=self.user,
            name='Test Project',
            location='Brazil'
        )
        
    def test_get_project_details(self):
        """Test getting project details"""
        # Create analysis
        Analysis.objects.create(
            project=self.project,
            ndvi=0.75,
            evi=0.65,
            health_score=85.0
        )
        
        response = self.client.get(
            f'/api/projects/{self.project.id}/details',
            HTTP_X_USER_ID=str(self.user.id)
        )
        
        self.assertEqual(response.status_code, 200)
        data = response.json()
        self.assertTrue(data['success'])
        self.assertIn('health_metrics', data['data'])
        
    def test_refresh_analysis(self):
        """Test refreshing project analysis"""
        response = self.client.post(
            f'/api/projects/{self.project.id}/refresh',
            HTTP_X_USER_ID=str(self.user.id)
        )
        
        self.assertEqual(response.status_code, 200)
        data = response.json()
        self.assertTrue(data['success'])
        
        # Verify analysis created
        self.assertTrue(Analysis.objects.filter(project=self.project).exists())


class MLPipelineTests(TestCase):
    """Test ML pipeline endpoints"""
    
    def setUp(self):
        self.client = Client()
        self.user = User.objects.create_user(
            username='test@example.com',
            email='test@example.com',
            password='testpass123'
        )
        
    def test_generate_training_dataset(self):
        """Test training dataset generation"""
        response = self.client.post('/api/ml/generate-training-dataset',
            data=json.dumps({
                'region': {'lat': -3.0, 'lon': -60.0},
                'date_range': {'start': '2025-01-01', 'end': '2025-12-31'}
            }),
            content_type='application/json',
            HTTP_X_USER_ID=str(self.user.id)
        )
        
        self.assertEqual(response.status_code, 201)
        data = response.json()
        self.assertTrue(data['success'])
        self.assertIn('job_id', data['data'])


class PingTests(TestCase):
    """Test health check endpoints"""
    
    def test_ping(self):
        """Test ping endpoint"""
        response = self.client.get('/api/ping')
        
        self.assertEqual(response.status_code, 200)
        data = response.json()
        self.assertIn('message', data)
        
    def test_demo(self):
        """Test demo endpoint"""
        response = self.client.get('/api/demo')
        
        self.assertEqual(response.status_code, 200)
        data = response.json()
        self.assertIn('message', data)
