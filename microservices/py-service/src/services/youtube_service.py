"""
YouTube service implementation using yt-dlp.
Handles video extraction, searching, and streaming.
"""

import logging
import os
import shutil
from typing import Dict, Any, List, Optional
import yt_dlp
from .base import IVideoSource
from .utils import extract_canonical_youtube_url, extract_youtube_video_id

logger = logging.getLogger(__name__)


class MetadataExtractionError(Exception):
    """Raised when metadata extraction fails with a client-safe message."""

    def __init__(self, message: str, status_code: int = 502):
        super().__init__(message)
        self.status_code = status_code


class YouTubeService(IVideoSource):
    """Concrete implementation of video source operations using yt-dlp."""
    
    def __init__(self):
        """Initialize YouTubeService with yt-dlp."""
        self.timeout = 30

    def _build_opts(self, **extra: Any) -> Dict[str, Any]:
        opts: Dict[str, Any] = {
            "quiet": True,
            "no_warnings": True,
            "socket_timeout": self.timeout,
            "extract_flat": False,
            "skip_download": True,
            "noplaylist": True,
        }

        cookies_file = os.environ.get("YTDLP_COOKIES_FILE", "").strip()
        if cookies_file:
            if os.path.isfile(cookies_file):
                try:
                    # yt-dlp may update cookie jars; use a writable temp copy.
                    runtime_cookiefile = "/tmp/yt-dlp-cookies.txt"
                    shutil.copyfile(cookies_file, runtime_cookiefile)
                    opts["cookiefile"] = runtime_cookiefile
                except OSError as err:
                    logger.warning("yt-dlp: failed to copy cookie file for runtime use: %s", err)
            else:
                logger.warning("yt-dlp: YTDLP_COOKIES_FILE set but file not found: %s", cookies_file)

        opts.update(extra)
        return opts

    @staticmethod
    def _parse_download_error(error_msg: str) -> MetadataExtractionError:
        msg = error_msg.lower()
        if "private" in msg:
            return MetadataExtractionError("Video is private", 403)
        if "age-restricted" in msg or "age restricted" in msg:
            return MetadataExtractionError("Video is age-restricted", 403)
        if "sign in to confirm your age" in msg:
            return MetadataExtractionError("Video requires sign-in confirmation", 403)
        if "throttled" in msg or "precondition check failed" in msg:
            return MetadataExtractionError("YouTube temporarily throttled metadata requests", 503)
        if "requested format is not available" in msg or "only images are available" in msg:
            return MetadataExtractionError("Could not extract playable metadata from YouTube", 502)
        if "not available" in msg or "removed" in msg:
            return MetadataExtractionError("Video not found or unavailable", 404)
        return MetadataExtractionError(f"Failed to extract metadata: {error_msg}", 502)
    
    def get_video_info(self, url: str) -> Dict[str, Any]:
        """
        Extract comprehensive video information from a YouTube URL.
        
        Args:
            url: YouTube URL
            
        Returns:
            Dictionary with video details matching IdentifiedSong structure
        """
        canonical_url = extract_canonical_youtube_url(url)
        video_id = extract_youtube_video_id(url)

        targets: List[str] = []
        if video_id:
            targets.append(video_id)
        if canonical_url not in targets:
            targets.append(canonical_url)

        attempt_opts: List[Dict[str, Any]] = [
            {"extractor_args": {"youtube": {"player_client": ["web"]}}},
            {"extractor_args": {"youtube": {"player_client": ["android"]}}},
            {"extractor_args": {"youtube": {"player_client": ["web", "android"]}}},
            {},
        ]

        last_download_error: Optional[Exception] = None
        for target in targets:
            for extra_opts in attempt_opts:
                try:
                    with yt_dlp.YoutubeDL(self._build_opts(**extra_opts)) as ydl:
                        info = ydl.extract_info(target, download=False)

                    logger.info("Extracted info for video: %s", info.get("id"))

                    thumbnails = info.get("thumbnails", [])
                    image_url = thumbnails[-1]["url"] if thumbnails else ""
                    song_title = info.get("track") or info.get("title", "")
                    song_artist = info.get("artist", "")
                    length_seconds = info.get("duration", 0)
                    description = info.get("description", "")
                    keywords = info.get("tags", []) or []

                    return {
                        "id": info.get("id"),
                        "source": info.get("webpage_url", canonical_url),
                        "imageUrl": image_url,
                        "songTitle": song_title,
                        "songArtist": song_artist,
                        "lengthSeconds": int(length_seconds),
                        "description": description,
                        "keywords": keywords if keywords else [],
                    }
                except yt_dlp.utils.DownloadError as err:
                    last_download_error = err
                except Exception as err:
                    logger.warning("Metadata extraction attempt failed for target=%s: %s", target, err)

        if last_download_error is not None:
            raise self._parse_download_error(str(last_download_error))

        raise MetadataExtractionError("Unable to extract metadata from YouTube", 502)
    
    @staticmethod
    def _format_duration(seconds: Optional[int]) -> str:
        """Format duration in seconds to H:MM:SS or MM:SS string."""
        if not seconds:
            return "0:00"
        seconds = int(seconds)
        h = seconds // 3600
        m = (seconds % 3600) // 60
        s = seconds % 60
        if h > 0:
            return f"{h}:{m:02d}:{s:02d}"
        return f"{m}:{s:02d}"

    def search_videos(self, keyword: str, limit: int = 20) -> List[Dict[str, Any]]:
        """
        Search for videos on YouTube.

        Returns a list shaped to match the server's SearchResultItem contract so
        Jackson can deserialize it without field-name mismatches.
        """
        try:
            search_opts = {
                'quiet': True,
                'no_warnings': True,
                'extract_flat': 'in_playlist',
                'default_search': 'ytsearch',
            }

            with yt_dlp.YoutubeDL(search_opts) as ydl:
                results = ydl.extract_info(f"ytsearch{limit}:{keyword}", download=False)

                items = []
                for entry in (results.get('entries') or [])[:limit]:
                    video_id = entry.get('id', '')
                    url = entry.get('url') or (f"https://www.youtube.com/watch?v={video_id}" if video_id else '')

                    # Build thumbnails list
                    raw_thumbnails = entry.get('thumbnails') or []
                    thumbnails = [
                        {'url': t.get('url', ''), 'width': t.get('width') or 0, 'height': t.get('height') or 0}
                        for t in raw_thumbnails if t.get('url')
                    ]
                    thumbnail = entry.get('thumbnail') or (thumbnails[-1]['url'] if thumbnails else '')

                    # Build author object
                    channel_name = entry.get('channel') or entry.get('uploader') or ''
                    channel_id = entry.get('channel_id') or entry.get('uploader_id') or ''
                    channel_url = entry.get('channel_url') or entry.get('uploader_url') or ''
                    empty_avatar = {'url': '', 'width': 0, 'height': 0}
                    author = {
                        'name': channel_name,
                        'channelID': channel_id,
                        'url': channel_url,
                        'bestAvatar': empty_avatar,
                        'avatars': [],
                        'ownerBadges': [],
                        'verified': False,
                    }

                    # Derive live/upcoming from live_status
                    live_status = entry.get('live_status') or ''
                    is_live = live_status in ('is_live', 'post_live')
                    is_upcoming = live_status == 'is_upcoming'

                    item = {
                        'type': 'video',
                        'name': entry.get('title', ''),
                        'id': video_id,
                        'url': url,
                        'thumbnail': thumbnail,
                        'thumbnails': thumbnails,
                        'isUpcoming': is_upcoming,
                        'upcoming': None,
                        'isLive': is_live,
                        'badges': [],
                        'author': author,
                        'description': entry.get('description') or '',
                        'views': entry.get('view_count') or 0,
                        'duration': self._format_duration(entry.get('duration')),
                        'uploadedAt': entry.get('upload_date') or '',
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
