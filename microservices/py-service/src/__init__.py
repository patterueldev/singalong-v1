"""
Song Service - Python Flask microservice.
Replaces the JavaScript js-service.

API Endpoints:
- POST /identify: Identify song from YouTube URL
- POST /download: Download video with optional bandwidth throttling
- GET /search: Search for videos
- POST /enhance: Enhance metadata using OpenAI
"""

from .main import create_app

__all__ = ['create_app']
