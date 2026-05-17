# Python Flask Microservice - API Testing Guide

## Quick Start

### Build the Docker Image
```bash
docker build -t singalong-py:1.0.0 microservices/py-service
```

### Run the Service
```bash
docker run -p 3000:3000 \
  -e FLASK_ENV=development \
  -e OPENAI_API_KEY=your_api_key \
  -e OPENAI_MODEL=gpt-4-turbo-preview \
  singalong-py:1.0.0
```

### Health Check
```bash
curl http://localhost:3000/health

# Expected Response:
{
  "status": "healthy",
  "service": "py-service",
  "version": "1.0.0"
}
```

## API Endpoints

### 1. POST /identify - Extract Video Information

**URL**: `http://localhost:3000/identify`

**Method**: POST

**Content-Type**: application/json

**Request**:
```bash
curl -X POST http://localhost:3000/identify \
  -H "Content-Type: application/json" \
  -d '{
    "url": "https://www.youtube.com/watch?v=jNQXAC9IVRw"
  }'
```

**Successful Response (200)**:
```json
{
  "id": "jNQXAC9IVRw",
  "source": "https://www.youtube.com/watch?v=jNQXAC9IVRw",
  "imageUrl": "https://i.ytimg.com/vi/jNQXAC9IVRw/maxresdefault.jpg",
  "songTitle": "Me at the zoo",
  "songArtist": "jawed",
  "songLanguage": "",
  "isOffVocal": false,
  "videoHasLyrics": false,
  "songLyrics": "",
  "lengthSeconds": 18,
  "metadata": {
    "description": "Me at the zoo...",
    "keywords": ["YouTube", "video"]
  }
}
```

**Error Response (400)**:
```json
{
  "success": false,
  "message": "Missing required field: url"
}
```

**Error Response (500)**:
```json
{
  "success": false,
  "message": "Error extracting video info: [error details]"
}
```

---

### 2. POST /download - Download Video with Throttling

**URL**: `http://localhost:3000/download`

**Method**: POST

**Content-Type**: application/json

**Request without throttling**:
```bash
curl -X POST http://localhost:3000/download \
  -H "Content-Type: application/json" \
  -d '{
    "url": "https://www.youtube.com/watch?v=jNQXAC9IVRw",
    "filename": "song.mp4"
  }' \
  --output song.mp4
```

**Request with bandwidth throttling** (5 Mbps):
```bash
curl -X POST http://localhost:3000/download \
  -H "Content-Type: application/json" \
  -d '{
    "url": "https://www.youtube.com/watch?v=jNQXAC9IVRw",
    "filename": "song.mp4",
    "simulatedDelay": 5
  }' \
  --output song.mp4
```

**Response Headers**:
```
Content-Type: video/mp4
Content-Disposition: attachment; filename=song.mp4
Content-Length: [file-size-in-bytes]
```

**Response Body**: Binary video stream

**Error Response (400)**:
```json
{
  "success": false,
  "message": "Missing required field: url"
}
```

**Error Response (500)**:
```json
{
  "success": false,
  "message": "Error downloading song: [error details]"
}
```

---

### 3. GET /search - Search YouTube Videos

**URL**: `http://localhost:3000/search`

**Method**: GET

**Query Parameters**:
- `keyword` (required): Search query
- `limit` (optional, default=20): Maximum results

**Request**:
```bash
# Basic search (default 20 results)
curl "http://localhost:3000/search?keyword=despacito"

# With custom limit
curl "http://localhost:3000/search?keyword=despacito&limit=5"
```

**Successful Response (200)**:
```json
[
  {
    "id": "kJQP7kiw9Fk",
    "title": "Luis Fonsi - Despacito ft. Daddy Yankee",
    "url": "https://www.youtube.com/watch?v=kJQP7kiw9Fk",
    "thumbnail": "https://i.ytimg.com/vi/kJQP7kiw9Fk/default.jpg",
    "duration": 228,
    "channel": "Luis Fonsi"
  },
  {
    "id": "W5pLVXHXQPw",
    "title": "DESPACITO (Lyrics) Luis Fonsi ft Daddy Yankee",
    "url": "https://www.youtube.com/watch?v=W5pLVXHXQPw",
    "thumbnail": "https://i.ytimg.com/vi/W5pLVXHXQPw/default.jpg",
    "duration": 234,
    "channel": "Lyrics Channel"
  }
]
```

**Error Response (400)**:
```json
{
  "success": false,
  "message": "Missing required parameter: keyword"
}
```

**Error Response (500)**:
```json
{
  "success": false,
  "message": "Error searching songs: [error details]"
}
```

---

### 4. POST /enhance - Enhance Metadata with AI

**URL**: `http://localhost:3000/enhance`

**Method**: POST

**Content-Type**: application/json

**Headers**: 
- `openai-key` (required unless OPENAI_API_KEY env var is set)
- `openai-model` (required unless OPENAI_MODEL env var is set)

**Request with headers**:
```bash
curl -X POST http://localhost:3000/enhance \
  -H "Content-Type: application/json" \
  -H "openai-key: sk-..." \
  -H "openai-model: gpt-4-turbo-preview" \
  -d '{
    "id": "jNQXAC9IVRw",
    "songTitle": "Despacito (Karaoke Version)",
    "metadata": {
      "description": "Despacito karaoke with lyrics",
      "keywords": ["karaoke", "despacito", "lyrics"]
    }
  }'
```

**Request with environment variables**:
```bash
# Assuming OPENAI_API_KEY and OPENAI_MODEL are set
curl -X POST http://localhost:3000/enhance \
  -H "Content-Type: application/json" \
  -d '{
    "id": "jNQXAC9IVRw",
    "songTitle": "Despacito (Karaoke Version)",
    "metadata": {
      "description": "Despacito karaoke",
      "keywords": ["karaoke", "despacito"]
    }
  }'
```

**Successful Response (200)**:
```json
{
  "originalTitle": "Despacito (Karaoke Version)",
  "artist": "Luis Fonsi ft. Daddy Yankee",
  "language": "Spanish",
  "genres": ["Latin", "Pop", "Reggaeton"],
  "romanizedTitle": "Despacito (Karaoke Version)",
  "englishTitle": "Slowly (Karaoke Version)",
  "relevantTags": ["karaoke", "lyrics", "spanish-song", "popular"],
  "isOffVocal": true,
  "videoHasLyrics": true
}
```

**Error Response (400 - Missing field)**:
```json
{
  "success": false,
  "message": "Missing required field: songTitle"
}
```

**Error Response (400 - Missing OpenAI key)**:
```json
{
  "success": false,
  "message": "Missing OpenAI API key. Provide via 'openai-key' header or OPENAI_API_KEY env var"
}
```

**Error Response (500)**:
```json
{
  "success": false,
  "message": "Error enhancing metadata: [error details]"
}
```

---

## Complete Integration Example

```bash
#!/bin/bash

# Set environment variables
export YOUTUBE_URL="https://www.youtube.com/watch?v=jNQXAC9IVRw"
export OPENAI_KEY="sk-your-api-key"
export OPENAI_MODEL="gpt-4-turbo-preview"
export SERVICE_URL="http://localhost:3000"

echo "1. Health Check"
curl -s $SERVICE_URL/health | jq .

echo -e "\n2. Identify Video"
IDENTIFY=$(curl -s -X POST $SERVICE_URL/identify \
  -H "Content-Type: application/json" \
  -d "{\"url\": \"$YOUTUBE_URL\"}")
echo $IDENTIFY | jq .

VIDEO_ID=$(echo $IDENTIFY | jq -r '.id')
SONG_TITLE=$(echo $IDENTIFY | jq -r '.songTitle')

echo -e "\n3. Search for Similar Videos"
curl -s "$SERVICE_URL/search?keyword=$SONG_TITLE&limit=3" | jq .

echo -e "\n4. Enhance Metadata"
curl -s -X POST $SERVICE_URL/enhance \
  -H "Content-Type: application/json" \
  -H "openai-key: $OPENAI_KEY" \
  -H "openai-model: $OPENAI_MODEL" \
  -d "{
    \"id\": \"$VIDEO_ID\",
    \"songTitle\": \"$SONG_TITLE\",
    \"metadata\": {
      \"description\": \"Test video\",
      \"keywords\": [\"test\"]
    }
  }" | jq .

echo -e "\n5. Download Video (sample with throttling)"
echo "Note: This would download the full video"
# curl -X POST $SERVICE_URL/download \
#   -H "Content-Type: application/json" \
#   -d "{
#     \"url\": \"$YOUTUBE_URL\",
#     \"filename\": \"output.mp4\",
#     \"simulatedDelay\": 5
#   }" \
#   --output output.mp4
```

---

## Using Postman

### Import Collection

1. Create new collection named "Song Service"
2. Create folders: Endpoints, Tests

#### Endpoint: Health Check
- **Request**: GET http://localhost:3000/health
- **Tests**: 
  ```javascript
  pm.test("Status code is 200", () => {
    pm.response.to.have.status(200);
  });
  pm.test("Response is healthy", () => {
    pm.expect(pm.response.json().status).to.equal("healthy");
  });
  ```

#### Endpoint: Identify
- **Request**: POST http://localhost:3000/identify
- **Body** (raw JSON):
  ```json
  {
    "url": "https://www.youtube.com/watch?v=jNQXAC9IVRw"
  }
  ```
- **Tests**:
  ```javascript
  pm.test("Status code is 200", () => {
    pm.response.to.have.status(200);
  });
  pm.test("Response has required fields", () => {
    const json = pm.response.json();
    pm.expect(json).to.have.property('id');
    pm.expect(json).to.have.property('songTitle');
    pm.expect(json).to.have.property('metadata');
  });
  ```

#### Endpoint: Search
- **Request**: GET http://localhost:3000/search?keyword=despacito&limit=5
- **Tests**:
  ```javascript
  pm.test("Status code is 200", () => {
    pm.response.to.have.status(200);
  });
  pm.test("Response is array", () => {
    pm.expect(pm.response.json()).to.be.an('array');
  });
  ```

#### Endpoint: Enhance
- **Request**: POST http://localhost:3000/enhance
- **Headers**:
  - `openai-key`: sk-...
  - `openai-model`: gpt-4-turbo-preview
- **Body** (raw JSON):
  ```json
  {
    "id": "jNQXAC9IVRw",
    "songTitle": "Me at the zoo",
    "metadata": {
      "description": "First YouTube video",
      "keywords": ["youtube", "test"]
    }
  }
  ```
- **Tests**:
  ```javascript
  pm.test("Status code is 200", () => {
    pm.response.to.have.status(200);
  });
  pm.test("Response has enhanced fields", () => {
    const json = pm.response.json();
    pm.expect(json).to.have.property('artist');
    pm.expect(json).to.have.property('language');
    pm.expect(json).to.have.property('genres');
  });
  ```

---

## Error Handling Examples

### Missing Required Field
```bash
curl -X POST http://localhost:3000/identify \
  -H "Content-Type: application/json" \
  -d '{}'

# Response: 400
# {
#   "success": false,
#   "message": "Missing required field: url"
# }
```

### Invalid YouTube URL
```bash
curl -X POST http://localhost:3000/identify \
  -H "Content-Type: application/json" \
  -d '{"url": "https://www.youtube.com/watch?v=invalid"}'

# Response: 500
# {
#   "success": false,
#   "message": "Error extracting video info: [error details]"
# }
```

### Missing OpenAI Credentials
```bash
curl -X POST http://localhost:3000/enhance \
  -H "Content-Type: application/json" \
  -d '{
    "id": "test",
    "songTitle": "Test Song",
    "metadata": {}
  }'

# Response: 400
# {
#   "success": false,
#   "message": "Missing OpenAI API key..."
# }
```

---

## Performance Notes

- **Identify**: ~2-5 seconds (depends on YouTube API)
- **Search**: ~1-3 seconds (depends on search results count)
- **Enhance**: ~3-10 seconds (depends on OpenAI API)
- **Download**: Variable (depends on video size and bandwidth)

---

## Troubleshooting

### Connection Refused
- Ensure service is running on port 3000
- Check Docker container status: `docker ps`

### Timeouts
- YouTube operations can be slow on first request
- Increase curl timeout: `curl --max-time 30 ...`

### OpenAI Errors
- Verify API key is valid
- Check model name matches your OpenAI subscription
- Monitor OpenAI API status

### Memory Issues
- Large video downloads need sufficient memory
- Consider setting ulimits in Docker
