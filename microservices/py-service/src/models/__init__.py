"""
Models for the Song API service.
Using Pydantic for type validation and serialization.
"""

from pydantic import BaseModel, Field
from typing import Optional, List, Dict, Any


class Metadata(BaseModel):
    """Metadata associated with a song."""
    description: str = ""
    keywords: List[str] = Field(default_factory=list)


class IdentifiedSong(BaseModel):
    """Identified song details extracted from YouTube."""
    id: str
    source: str
    imageUrl: str
    songTitle: str
    songArtist: str = ""
    songLanguage: str = ""
    isOffVocal: bool = False
    videoHasLyrics: bool = False
    songLyrics: str = ""
    lengthSeconds: int
    metadata: Metadata

    class Config:
        populate_by_name = True


class IdentifyRequest(BaseModel):
    """Request body for /identify endpoint."""
    url: str


class EnhancedSong(BaseModel):
    """Enhanced song details from OpenAI."""
    originalTitle: str
    artist: str
    language: str
    genres: List[str]
    romanizedTitle: str
    englishTitle: str
    relevantTags: List[str]
    isOffVocal: bool
    videoHasLyrics: bool

    class Config:
        populate_by_name = True


class EnhanceRequest(BaseModel):
    """Request body for /enhance endpoint."""
    id: str
    songTitle: str
    metadata: Optional[Dict[str, Any]] = None


class DownloadRequest(BaseModel):
    """Request body for /download endpoint."""
    url: str
    filename: str
    simulatedDelay: Optional[float] = None  # in Mbps


class SearchResult(BaseModel):
    """Individual search result from YouTube."""
    id: Optional[str] = None
    title: Optional[str] = None
    url: Optional[str] = None
    thumbnail: Optional[str] = None
    duration: Optional[int] = None
    channel: Optional[str] = None

    class Config:
        populate_by_name = True
        extra = "allow"  # Allow extra fields from yt-dlp


class ErrorResponse(BaseModel):
    """Standard error response."""
    success: bool = False
    message: str
