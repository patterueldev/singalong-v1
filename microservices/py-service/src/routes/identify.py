"""
Route handlers for song identification.
Handles POST /identify endpoint.
"""

import logging
from flask import Blueprint, request, jsonify
from ..models import IdentifiedSong, Metadata, ErrorResponse
from ..services import YouTubeService, MetadataExtractionError

logger = logging.getLogger(__name__)
identify_bp = Blueprint('identify', __name__)

# Initialize service (would be injected in production)
youtube_service = YouTubeService()


@identify_bp.route('/identify', methods=['POST'])
def identify():
    """
    Identify a song from a YouTube URL.
    
    Request body:
        {
            "url": "https://www.youtube.com/watch?v=..."
        }
    
    Returns:
        IdentifiedSong JSON object
    """
    try:
        data = request.get_json()
        
        if not data or not data.get('url'):
            return jsonify({
                "success": False,
                "message": "Missing required field: url"
            }), 400
        
        url = data['url']
        logger.info(f"Identifying song from: {url}")
        
        # Extract video info
        video_info = youtube_service.get_video_info(url)
        
        # Create response model
        identified_song = IdentifiedSong(
            id=video_info['id'],
            source=video_info['source'],
            imageUrl=video_info['imageUrl'],
            songTitle=video_info['songTitle'],
            songArtist=video_info['songArtist'],
            songLanguage="",
            isOffVocal=False,
            videoHasLyrics=False,
            songLyrics="",
            lengthSeconds=video_info['lengthSeconds'],
            metadata=Metadata(
                description=video_info['description'],
                keywords=video_info['keywords']
            )
        )
        
        logger.info(f"Successfully identified: {identified_song.songTitle}")
        return jsonify(identified_song.model_dump(by_alias=False)), 200
    
    except MetadataExtractionError as error:
        logger.error(f"Metadata extraction error: {str(error)}")
        return jsonify({
            "success": False,
            "message": str(error)
        }), error.status_code

    except Exception as error:
        logger.error(f"Error identifying song: {str(error)}")
        return jsonify({
            "success": False,
            "message": str(error)
        }), 500
