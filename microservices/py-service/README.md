# Python Song Service (py-service)

A Python Flask microservice that replaces the JavaScript js-service. It provides YouTube integration with song identification, downloading, searching, and metadata enhancement using OpenAI.

## Architecture

This service follows **SOLID principles**:

- **Single Responsibility**: Each service handles one specific concern (YouTube operations, streaming, enhancement)
- **Open/Closed**: Services are extensible without modifying existing code
- **Liskov Substitution**: Service interfaces with consistent contracts
- **Interface Segregation**: Separate concerns (`IVideoSource`, `IEnhancer`, `IStreamingService`)
- **Dependency Inversion**: Routes depend on service abstractions, not concrete implementations

## API Endpoints

### 1. POST /identify
Identify a song from a YouTube URL.

**Request:**
```json
{
  "url": "https://www.youtube.com/watch?v=..."
}
```

**Response:**
```json
{
  "id": "videoId",
  "source": "video_url",
  "imageUrl": "thumbnail_url",
  "songTitle": "title",
  "songArtist": "artist",
  "songLanguage": "",
  "isOffVocal": false,
  "videoHasLyrics": false,
  "songLyrics": "",
  "lengthSeconds": 123,
  "metadata": {
    "description": "...",
    "keywords": []
  }
}
```

### 2. POST /download
Download a video from YouTube with optional bandwidth throttling.

**Request:**
```json
{
  "url": "https://www.youtube.com/watch?v=...",
  "filename": "output.mp4",
  "simulatedDelay": 5
}
```

**Response:**
Binary video stream with `Content-Disposition` header.

- `simulatedDelay`: Optional speed limit in Mbps

### 3. GET /search
Search for videos on YouTube.

**Query Parameters:**
- `keyword` (required): Search query
- `limit` (optional, default=20): Maximum results

**Response:**
```json
[
  {
    "id": "videoId",
    "title": "Video Title",
    "url": "https://www.youtube.com/watch?v=...",
    "thumbnail": "thumbnail_url",
    "duration": 300,
    "channel": "Channel Name"
  }
]
```

### 4. POST /enhance
Enhance song metadata using OpenAI API.

**Headers:**
- `openai-key`: OpenAI API key (or use `OPENAI_API_KEY` env var)
- `openai-model`: Model to use (or use `OPENAI_MODEL` env var)

**Request:**
```json
{
  "id": "videoId",
  "songTitle": "Song Title",
  "metadata": {
    "description": "...",
    "keywords": []
  }
}
```

**Response:**
```json
{
  "originalTitle": "title",
  "artist": "artist",
  "language": "language",
  "genres": ["genre1", "genre2"],
  "romanizedTitle": "romanized",
  "englishTitle": "english",
  "relevantTags": ["tag1", "tag2"],
  "isOffVocal": false,
  "videoHasLyrics": false
}
```

## Setup

### Local Development

1. Install Python 3.12+
2. Create virtual environment:
   ```bash
   python -m venv venv
   source venv/bin/activate  # On Windows: venv\Scripts\activate
   ```

3. Install dependencies:
   ```bash
   pip install -r requirements.txt
   ```

4. Create `.env` file:
   ```bash
   cp .env.example .env
   ```

5. Update `.env` with your configuration

6. Run the service:
   ```bash
   python src/main.py
   ```

The service will start on `http://localhost:3000`

### Docker

Build and run with Docker:

```bash
docker build -t singalong-py:1.0.0 .
docker run -p 3000:3000 \
  -e OPENAI_API_KEY=your_key \
  -e OPENAI_MODEL=gpt-4-turbo-preview \
  -e YTDLP_COOKIES_FILE=/app/cookies/cookies.txt \
  -v /absolute/path/to/cookies.txt:/app/cookies/cookies.txt:ro \
  singalong-py:1.0.0
```

## Dependencies

- **Flask**: Web framework
- **yt-dlp**: YouTube video extraction and downloading
- **openai**: OpenAI API integration
- **pydantic**: Type validation and serialization
- **requests**: HTTP client
- **python-dotenv**: Environment configuration

## Service Structure

```
src/
├── main.py           # Flask application factory
├── models/           # Pydantic models for type safety
│   └── __init__.py
├── services/         # Business logic layer
│   ├── base.py       # Abstract interfaces (SOLID)
│   ├── youtube_service.py
│   ├── streaming_service.py
│   ├── enhancement_service.py
│   └── __init__.py
└── routes/           # HTTP endpoint handlers
    ├── identify.py
    ├── download.py
    ├── search.py
    ├── enhance.py
    └── __init__.py
```

## Error Handling

All endpoints return standard error responses:

```json
{
  "success": false,
  "message": "Error description"
}
```

HTTP Status Codes:
- `200`: Success
- `400`: Bad request (missing fields, invalid input)
- `500`: Server error

## Environment Variables

- `FLASK_ENV`: `development` or `production`
- `PORT`: Server port (default: 3000)
- `OPENAI_API_KEY`: OpenAI API key
- `OPENAI_MODEL`: OpenAI model to use (default: gpt-4)
- `SONG_DOWNLOAD_PATH`: Path for storing downloaded files
- `LOG_LEVEL`: Logging level (default: INFO)
- `YTDLP_COOKIES_FILE`: Optional absolute path to a Netscape cookies file for yt-dlp (helps with YouTube bot-detection/age-gate edge cases)

When running with Docker Compose in this repo, the host cookie file is configured via `YTDLP_COOKIES_PATH` in the root `.env`, and mounted into py-service as `/app/cookies/cookies.txt`.

## Logging

Logs are output to console with timestamps and log levels. Format: `[TIMESTAMP] [SERVICE] [LEVEL] [MESSAGE]`

## Health Check

Endpoint: `GET /health`

Response:
```json
{
  "status": "healthy",
  "service": "py-service",
  "version": "1.0.0"
}
```
