"""
Streaming service for handling video downloads with optional bandwidth throttling.
Follows SOLID principles by separating streaming logic from video source logic.
"""

import logging
import time
import io
from typing import Optional, BinaryIO
from .base import IStreamingService
import yt_dlp

logger = logging.getLogger(__name__)


class StreamingService(IStreamingService):
    """
    Handles streaming of video content with optional bandwidth throttling.
    Implements simulated delay to throttle download speed.
    """
    
    def __init__(self):
        """Initialize StreamingService."""
        self.buffer_size = 8192  # 8KB chunks
    
    def stream_with_throttle(
        self,
        url: str,
        filename: str,
        simulated_delay: Optional[float] = None
    ) -> tuple:
        """
        Create a streaming iterator that yields video chunks with optional throttling.
        
        Args:
            url: YouTube URL to stream
            filename: Original filename for Content-Disposition
            simulated_delay: Speed in Mbps (will throttle download to this speed)
            
        Returns:
            Tuple of (iterator, total_size) for streaming
        """
        try:
            logger.info(f"Starting stream for: {url}")
            if simulated_delay:
                logger.info(f"Throttling to {simulated_delay} Mbps")
            
            # Configure yt-dlp for streaming
            ydl_opts = {
                'quiet': False,
                'no_warnings': False,
                'format': 'best[ext=mp4]',
                'socket_timeout': 30,
            }
            
            with yt_dlp.YoutubeDL(ydl_opts) as ydl:
                info = ydl.extract_info(url, download=False)
                
                # Get the direct download URL from the best format
                formats = info.get('formats', [])
                if not formats:
                    raise ValueError("No formats available for this video")
                
                # Find the best format with direct URL
                best_format = formats[-1]  # Usually the best quality
                download_url = best_format.get('url') or info.get('url')
                
                if not download_url:
                    raise ValueError("Could not get download URL")
                
                # Get total size if available
                total_size = best_format.get('filesize') or int(best_format.get('filesize_approx', 0))
                
                logger.info(f"Using format: {best_format.get('format_id')}")
                logger.info(f"Total size: {total_size} bytes")
                
                # Create iterator with optional throttling
                iterator = self._create_stream_iterator(
                    download_url,
                    simulated_delay,
                    total_size
                )
                
                return iterator, total_size
        
        except Exception as e:
            logger.error(f"Error setting up stream: {str(e)}")
            raise
    
    def _create_stream_iterator(
        self,
        url: str,
        simulated_delay: Optional[float] = None,
        total_size: int = 0
    ):
        """
        Create a generator that yields chunks with optional throttling.
        
        Args:
            url: Direct download URL
            simulated_delay: Speed in Mbps
            total_size: Total file size in bytes
            
        Yields:
            Chunks of video data
        """
        import requests
        
        try:
            response = requests.get(url, stream=True, timeout=30)
            response.raise_for_status()
            
            downloaded = 0
            
            for chunk in response.iter_content(chunk_size=self.buffer_size):
                if chunk:
                    downloaded += len(chunk)
                    
                    # Log progress
                    if total_size > 0:
                        progress = (downloaded / total_size) * 100
                        logger.info(f"Downloading... {progress:.1f}% ({downloaded}/{total_size})")
                    else:
                        logger.info(f"Downloading... {downloaded} bytes")
                    
                    # Apply throttling if specified
                    if simulated_delay:
                        delay = self._calculate_delay(len(chunk), simulated_delay)
                        time.sleep(delay)
                    
                    yield chunk
            
            logger.info("Download complete")
        
        except Exception as e:
            logger.error(f"Error during streaming: {str(e)}")
            raise
    
    @staticmethod
    def _calculate_delay(chunk_size: int, mbps: float) -> float:
        """
        Calculate delay in seconds based on chunk size and desired bandwidth.
        
        Formula: delay = (bytes * 8 bits/byte) / (Mbps * 1,000,000 bits/second)
        
        Args:
            chunk_size: Size of chunk in bytes
            mbps: Desired bandwidth in Megabits per second
            
        Returns:
            Delay in seconds
        """
        # Convert chunk size to bits
        bits = chunk_size * 8
        
        # Convert Mbps to bits per second
        bits_per_second = mbps * 1_000_000
        
        # Calculate delay
        delay = bits / bits_per_second
        
        return delay
