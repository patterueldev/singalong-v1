"""
Route handlers for song enhancement.
Handles POST /enhance endpoint with OpenAI integration.
"""

import logging
import os
from flask import Blueprint, request, jsonify
from ..models import EnhanceRequest
from ..services import EnhancementService

logger = logging.getLogger(__name__)
enhance_bp = Blueprint('enhance', __name__)

# Initialize service (would be injected in production)
enhancement_service = EnhancementService()


@enhance_bp.route('/enhance', methods=['POST'])
def enhance():
    """
    Enhance song metadata using OpenAI API.
    
    Request body:
        {
            "id": "video_id",
            "songTitle": "song_title",
            "metadata": {...}
        }
    
    Headers:
        - openai-key: OpenAI API key
        - openai-model: Model to use (e.g., gpt-4-turbo-preview)
    
    Returns:
        Enhanced song metadata JSON
    """
    try:
        data = request.get_json()
        
        if not data or not data.get('songTitle'):
            return jsonify({
                "success": False,
                "message": "Missing required field: songTitle"
            }), 400
        
        # Extract from request
        video_id = data.get('id', '')
        song_title = data.get('songTitle')
        metadata = data.get('metadata', {})
        
        # Get OpenAI credentials from headers or environment
        openai_key = request.headers.get('openai-key') or os.getenv('OPENAI_API_KEY')
        openai_model = request.headers.get('openai-model') or os.getenv('OPENAI_MODEL', 'gpt-4')
        
        if not openai_key:
            return jsonify({
                "success": False,
                "message": "Missing OpenAI API key. Provide via 'openai-key' header or OPENAI_API_KEY env var"
            }), 400
        
        if not openai_model:
            return jsonify({
                "success": False,
                "message": "Missing OpenAI model. Provide via 'openai-model' header or OPENAI_MODEL env var"
            }), 400
        
        logger.info(f"Enhancing metadata for: {song_title}")
        logger.info(f"Using model: {openai_model}")
        
        # Enhance metadata
        enhanced = enhancement_service.enhance_metadata(
            video_id,
            song_title,
            metadata,
            openai_key,
            openai_model
        )
        
        logger.info(f"Successfully enhanced: {enhanced}")
        return jsonify(enhanced), 200
    
    except Exception as error:
        logger.error(f"Error enhancing metadata: {str(error)}")
        return jsonify({
            "success": False,
            "message": str(error)
        }), 500
