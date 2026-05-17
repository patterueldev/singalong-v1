"""
Unit tests for Song Service.
Tests individual services and endpoints.
"""

import unittest
from src.main import create_app
from src.services import YouTubeService, StreamingService, EnhancementService


class TestServices(unittest.TestCase):
    """Test service instantiation and interface compliance."""
    
    def test_youtube_service_creation(self):
        """Test YouTubeService can be instantiated."""
        service = YouTubeService()
        self.assertIsNotNone(service)
        self.assertTrue(hasattr(service, 'get_video_info'))
        self.assertTrue(hasattr(service, 'search_videos'))
        self.assertTrue(hasattr(service, 'get_video_stream'))
    
    def test_streaming_service_creation(self):
        """Test StreamingService can be instantiated."""
        service = StreamingService()
        self.assertIsNotNone(service)
        self.assertTrue(hasattr(service, 'stream_with_throttle'))
    
    def test_enhancement_service_creation(self):
        """Test EnhancementService can be instantiated."""
        service = EnhancementService()
        self.assertIsNotNone(service)
        self.assertTrue(hasattr(service, 'enhance_metadata'))


class TestFlaskApp(unittest.TestCase):
    """Test Flask application setup."""
    
    def setUp(self):
        """Set up test client."""
        self.app = create_app()
        self.client = self.app.test_client()
    
    def test_health_endpoint(self):
        """Test health check endpoint."""
        response = self.client.get('/health')
        self.assertEqual(response.status_code, 200)
        data = response.get_json()
        self.assertEqual(data['status'], 'healthy')
        self.assertEqual(data['service'], 'py-service')
    
    def test_identify_missing_url(self):
        """Test identify endpoint with missing URL."""
        response = self.client.post('/identify', json={})
        self.assertEqual(response.status_code, 400)
        data = response.get_json()
        self.assertFalse(data['success'])
        self.assertIn('url', data['message'].lower())
    
    def test_search_missing_keyword(self):
        """Test search endpoint with missing keyword."""
        response = self.client.get('/search')
        self.assertEqual(response.status_code, 400)
        data = response.get_json()
        self.assertFalse(data['success'])
    
    def test_enhance_missing_song_title(self):
        """Test enhance endpoint with missing song title."""
        response = self.client.post('/enhance', json={})
        self.assertEqual(response.status_code, 400)
        data = response.get_json()
        self.assertFalse(data['success'])
    
    def test_download_missing_url(self):
        """Test download endpoint with missing URL."""
        response = self.client.post('/download', json={})
        self.assertEqual(response.status_code, 400)
        data = response.get_json()
        self.assertFalse(data['success'])
    
    def test_404_endpoint(self):
        """Test 404 error handling."""
        response = self.client.get('/nonexistent')
        self.assertEqual(response.status_code, 404)
        data = response.get_json()
        self.assertFalse(data['success'])


if __name__ == '__main__':
    unittest.main()
