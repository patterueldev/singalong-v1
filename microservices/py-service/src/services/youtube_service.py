"""
YouTube service implementation using yt-dlp.
Handles video extraction, searching, and streaming.
"""

import logging
from typing import Dict, Any, List, Optional
import yt_dlp
from .base import IVideoSource

logger = logging.getLogger(__name__)


class YouTubeService(IVideoSource):
    """Concrete implementation of video source operations using yt-dlp."""
    
    def __init__(self):
        """Initialize YouTubeService with yt-dlp."""
        self.ydl_opts = {
            'quiet': False,
            'no_warnings': False,
        }
    
    def get_video_info(self, url: str) -> Dict[str, Any]:
        """
        Extract comprehensive video information from a YouTube URL.
        
        Args:
            url: YouTube URL
            
        Returns:
            Dictionary with video details matching IdentifiedSong structure
        """
        try:
            with yt_dlp.YoutubeDL(self.ydl_opts) as ydl:
                info = ydl.extract_info(url, download=False)
                
                logger.info(f"Extracted info for video: {info.get('id')}")
                
                # Extract all available thumbnails and use the highest quality
                thumbnails = info.get('thumbnails', [])
                image_url = thumbnails[-1]['url'] if thumbnails else ""
                
                # Get video title - prefer song info if available
                song_title = info.get('track') or info.get('title', '')
                song_artist = info.get('artist', '')
                
                # Parse metadata
                length_seconds = info.get('duration', 0)
                description = info.get('description', '')
                keywords = info.get('tags', []) or []
                
                return {
                    'id': info.get('id'),
                    'source': info.get('webpage_url', url),
                    'imageUrl': image_url,
                    'songTitle': song_title,
                    'songArtist': song_artist,
                    'lengthSeconds': int(length_seconds),
                    'description': description,
                    'keywords': keywords if keywords else [],
                }
        
        except Exception as e:
            logger.error(f"Error extracting video info: {str(e)}")
            raise
    
    def search_videos(self, keyword: str, limit: int = 20) -> List[Dict[str, Any]]:
        """
        Search for videos on YouTube.
        
        Args:
            keyword: Search query
            limit: Maximum number of results
            
        Returns:
            List of video results
        """
        try:
            search_opts = {
                'quiet': False,
                'no_warnings': False,
                'extract_flat': 'in_playlist',
                'default_search': 'ytsearch',
            }
            
            with yt_dlp.YoutubeDL(search_opts) as ydl:
                results = ydl.extract_info(f"ytsearch{limit}:{keyword}", download=False)
                
                items = []
                if results.get('entries'):
                    for entry in results['entries'][:limit]:
                        item = {
                            'id': entry.get('id'),
                            'title': entry.get('title'),
                            'url': entry.get('url'),
                            'thumbnail': entry.get('thumbnail'),
                            'duration': entry.get('duration'),
                            'channel': entry.get('channel'),
                        }
                        items.append(item)
                
                logger.info(f"Found {len(items)} results for '{keyword}'")
                return items
        
        except Exception as e:
            logger.error(f"Error searching videos: {str(e)}")
            raise
    
    def get_video_stream(self, url: str) -> Any:
        """
        Get a downloadable video stream from a YouTube URL.
        
        Args:
            url: YouTube URL
            
        Returns:
            Video stream object
        """
        try:
            # Configure to get both video and audio
            stream_opts = {
                'quiet': False,
                'no_warnings': False,
                'format': 'best[ext=mp4]',  # Get best quality MP4
                'extract_audio': False,  # Keep as video
            }
            
            with yt_dlp.YoutubeDL(stream_opts) as ydl:
                # This returns info_dict which contains the format info
                info = ydl.extract_info(url, download=False)
                logger.info(f"Got stream info for: {info.get('id')}")
                
                # Return the info dict for further processing
                return info
        
        except Exception as e:
            logger.error(f"Error getting video stream: {str(e)}")
            raise
