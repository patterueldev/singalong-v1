"""
Abstract service interfaces following SOLID principles.
These define contracts for concrete implementations.
"""

from abc import ABC, abstractmethod
from typing import Dict, Any, List, Optional
from io import BytesIO


class IVideoSource(ABC):
    """Interface for video source operations (YouTube)."""
    
    @abstractmethod
    def get_video_info(self, url: str) -> Dict[str, Any]:
        """Extract video information from a YouTube URL."""
        pass
    
    @abstractmethod
    def search_videos(self, keyword: str, limit: int = 20) -> List[Dict[str, Any]]:
        """Search for videos on YouTube."""
        pass
    
    @abstractmethod
    def get_video_stream(self, url: str) -> Any:
        """Get a downloadable video stream."""
        pass


class IEnhancer(ABC):
    """Interface for metadata enhancement."""
    
    @abstractmethod
    def enhance_metadata(
        self,
        video_id: str,
        song_title: str,
        metadata: Optional[Dict[str, Any]],
        openai_key: str,
        openai_model: str
    ) -> Dict[str, Any]:
        """Enhance song metadata using AI."""
        pass


class IStreamingService(ABC):
    """Interface for handling video streaming with optional throttling."""
    
    @abstractmethod
    def stream_with_throttle(
        self,
        stream: Any,
        filename: str,
        simulated_delay: Optional[float] = None
    ) -> BytesIO:
        """Stream video with optional bandwidth throttling."""
        pass
