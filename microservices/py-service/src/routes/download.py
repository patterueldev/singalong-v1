"""
Route handlers for song downloading.
Handles POST /download endpoint with bandwidth throttling.
"""

import logging
from flask import Blueprint, request, jsonify, Response
from ..models import DownloadRequest
from ..services import StreamingService

logger = logging.getLogger(__name__)
download_bp = Blueprint('download', __name__)

# Initialize service (would be injected in production)
streaming_service = StreamingService()


@download_bp.route('/download', methods=['POST'])
def download():
    """
    Download a video from YouTube with optional bandwidth throttling.
    
    Request body:
        {
            "url": "https://www.youtube.com/watch?v=...",
            "filename": "video.mp4",
            "simulatedDelay": 5  # Optional, in Mbps
        }
    
    Returns:
        Binary video stream with Content-Disposition header
    """
    try:
        data = request.get_json()
        
        if not data or not data.get('url'):
            return jsonify({
                "success": False,
                "message": "Missing required field: url"
            }), 400
        
        url = data['url']
        filename = data.get('filename', 'video.mp4')
        simulated_delay = data.get('simulatedDelay')
        
        logger.info(f"Starting download: {url}")
        logger.info(f"Filename: {filename}")
        if simulated_delay:
            logger.info(f"Simulated delay: {simulated_delay} Mbps")
        
        # Get streaming iterator
        stream_iterator, total_size = streaming_service.stream_with_throttle(
            url,
            filename,
            simulated_delay
        )
        
        # Create response with streaming
        def generate():
            try:
                for chunk in stream_iterator:
                    yield chunk
            except Exception as e:
                logger.error(f"Error during stream generation: {str(e)}")
                yield f"Error: {str(e)}".encode()
        
        response = Response(generate(), mimetype='video/mp4')
        response.headers['Content-Disposition'] = f'attachment; filename={filename}'
        
        if total_size:
            response.headers['Content-Length'] = str(total_size)
        
        logger.info(f"Download stream created for: {filename}")
        return response
    
    except Exception as error:
        logger.error(f"Error downloading song: {str(error)}")
        return jsonify({
            "success": False,
            "message": str(error)
        }), 500
