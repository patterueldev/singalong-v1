"""
Route handlers for video searching.
Handles GET /search endpoint.
"""

import logging
from flask import Blueprint, request, jsonify
from ..services import YouTubeService

logger = logging.getLogger(__name__)
search_bp = Blueprint('search', __name__)

# Initialize service (would be injected in production)
youtube_service = YouTubeService()


@search_bp.route('/search', methods=['GET'])
def search():
    """
    Search for videos on YouTube.
    
    Query parameters:
        - keyword (required): Search query
        - limit (optional, default=20): Maximum number of results
    
    Returns:
        JSON array of search results
    """
    try:
        keyword = request.args.get('keyword')
        limit = request.args.get('limit', default=20, type=int)
        
        if not keyword:
            return jsonify({
                "success": False,
                "message": "Missing required parameter: keyword"
            }), 400
        
        logger.info(f"Searching for: {keyword}")
        logger.info(f"Limit: {limit}")
        
        # Search videos
        results = youtube_service.search_videos(keyword, limit)
        
        logger.info(f"Found {len(results)} results for '{keyword}'")
        return jsonify(results), 200
    
    except Exception as error:
        logger.error(f"Error searching songs: {str(error)}")
        return jsonify({
            "success": False,
            "message": str(error)
        }), 500
