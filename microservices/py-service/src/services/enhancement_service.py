"""
Song enhancement service using OpenAI API.
Handles structured metadata enrichment using GPT models.
"""

import logging
import json
from typing import Dict, Any, Optional
from openai import OpenAI
from .base import IEnhancer

logger = logging.getLogger(__name__)


class EnhancementService(IEnhancer):
    """
    Enhances song metadata using OpenAI's structured output API.
    Uses Pydantic models for response validation.
    """
    
    def enhance_metadata(
        self,
        video_id: str,
        song_title: str,
        metadata: Optional[Dict[str, Any]],
        openai_key: str,
        openai_model: str
    ) -> Dict[str, Any]:
        """
        Enhance song metadata using OpenAI API.
        
        Args:
            video_id: YouTube video ID
            song_title: Original song title
            metadata: Additional metadata (description, keywords, etc.)
            openai_key: OpenAI API key
            openai_model: Model to use (e.g., gpt-4-turbo-preview)
            
        Returns:
            Enhanced song metadata
        """
        try:
            # Prepare the song data
            song_data = {
                "id": video_id,
                "songTitle": song_title,
                "metadata": metadata or {}
            }
            
            # Minify JSON for efficient transmission
            minified_data = json.dumps(song_data, separators=(',', ':'))
            logger.info(f"Sending to OpenAI: {minified_data}")
            
            # Initialize OpenAI client
            client = OpenAI(api_key=openai_key)
            
            # Call OpenAI with structured output
            completion = client.beta.chat.completions.parse(
                model=openai_model,
                messages=[
                    {
                        "role": "system",
                        "content": "Estimated song details based on the given metadata."
                    },
                    {
                        "role": "system",
                        "content": "If the title contains words like Karaoke, Instrumental or off vocal, it's usually off vocal"
                    },
                    {
                        "role": "system",
                        "content": "If the title contains words like Karaoke or Lyrics, the video usually has lyrics"
                    },
                    {
                        "role": "user",
                        "content": minified_data
                    }
                ],
                response_format=self._get_response_schema(),
            )
            
            # Extract the parsed response
            enhanced = completion.choices[0].message.parsed
            
            # Convert to dictionary
            result = {
                "originalTitle": enhanced.originalTitle,
                "artist": enhanced.artist,
                "language": enhanced.language,
                "genres": enhanced.genres,
                "romanizedTitle": enhanced.romanizedTitle,
                "englishTitle": enhanced.englishTitle,
                "relevantTags": enhanced.relevantTags,
                "isOffVocal": enhanced.isOffVocal,
                "videoHasLyrics": enhanced.videoHasLyrics,
            }
            
            logger.info(f"Enhanced song: {result}")
            return result
        
        except Exception as e:
            logger.error(f"Error enhancing metadata: {str(e)}")
            raise
    
    @staticmethod
    def _get_response_schema():
        """
        Get the response schema for OpenAI structured output.
        
        Returns:
            Response format object compatible with OpenAI API
        """
        from pydantic import BaseModel, Field
        from typing import List
        
        class EnhancedSongSchema(BaseModel):
            """Schema for OpenAI structured output."""
            originalTitle: str = Field(description="Original song title")
            artist: str = Field(description="Song artist name")
            language: str = Field(description="Language of the song")
            genres: List[str] = Field(description="Music genres")
            romanizedTitle: str = Field(description="Romanized title for non-Latin scripts")
            englishTitle: str = Field(description="English translation of title")
            relevantTags: List[str] = Field(description="Relevant tags for the song")
            isOffVocal: bool = Field(description="Whether it's an off-vocal/karaoke version")
            videoHasLyrics: bool = Field(description="Whether video displays lyrics")
        
        # Use the helper from OpenAI to convert Pydantic model to response format
        from openai.lib._pydantic import to_strict_json_schema
        
        return {
            "type": "json_schema",
            "json_schema": {
                "name": "EnhancedSong",
                "strict": True,
                "schema": to_strict_json_schema(EnhancedSongSchema)
            }
        }
