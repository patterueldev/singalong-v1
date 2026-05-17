# Singalong

Inspired by Karafun, Singalong is a karaoke app that allows users to sing along to their favorite songs. Users can search for songs, view the lyrics, and sing along to the music. Singalong also provides a scoring system to rate the user's performance.

## Quick Start

### 1. Prerequisites

- Flutter **3.24.4**
- Java **21**
- Melos
  ```bash
  dart pub global activate melos
  ```
- FlutterGen (currently optional, but included for consistency)
  ```bash
  dart pub global activate flutter_gen
  ```

### 2. Environment setup

Create `.env` from your existing local values (or `.env.example`) and fill at least:

- `SONG_DOWNLOAD_PATH`
- `MONGO_AUTO_INDEX_CREATION`
- `MONGO_INITDB_ROOT_USERNAME`
- `MONGO_INITDB_ROOT_PASSWORD`
- `MONGO_INITDB_DATABASE`
- `MONGO_DB`
- `MONGO_DB_USERNAME`
- `MONGO_DB_PASSWORD`

Optional:

- `OPENAI_API_KEY`
- `OPENAI_MODEL`
- `YTDLP_COOKIES_PATH` (default: `./data/cookies.txt`)

### 3. Bootstrap Flutter workspace

```bash
cd client
melos clean
melos bootstrap
```

### 4. Build and run stack

From repo root:

```bash
./docker.sh
```

This builds server + Flutter web apps, then builds and starts Docker services.

## Runtime notes

- **server**: runs in Docker
- **player**: run on macOS
- **admin**: served over network, e.g. `http://thursday.local:8081` or `http://localhost:8081`
  - iPad/iOS admin is currently broken (do not rely on it)
- **controller**: served over Cloudflare tunnel, e.g. `https://singalong.nicenature.space`

### Player assignment prerequisite (important)

`/admin/rooms/assign` expects `playerId` to already exist as an auth user.  
Idle socket presence alone is not enough.

If assignment returns `Player user not found`, first connect that player username once via `/session/connect`, then retry room assignment.

## MinIO one-time setup

After Docker is up, initialize MinIO access, create all required buckets, make them public, then upload `loop.mp4`.

```bash
# inside minio container shell
mc alias set myminio http://localhost:9000 $MINIO_ACCESS_KEY $MINIO_SECRET_KEY

# create buckets
mc mb myminio/assets
mc mb myminio/thumbnails
mc mb myminio/videos

# make all buckets publicly downloadable
mc anonymous set download myminio/assets
mc anonymous set download myminio/thumbnails
mc anonymous set download myminio/videos

# verify
mc anonymous get myminio/assets
mc anonymous get myminio/thumbnails
mc anonymous get myminio/videos

# upload loop asset
mc cp /path/to/loop.mp4 myminio/assets/loop.mp4
```

Equivalent from host:

```bash
docker exec -it minio-container sh
```

## Python service build note

If `py-service` fails during Docker build with `yt-dlp` resolution errors, ensure `microservices/py-service/requirements.txt` uses a valid modern version (currently `yt-dlp>=2026.3.17`).

## Refresh YouTube cookies for py-service

If YouTube starts rejecting metadata/download requests (bot checks, age gate, precondition errors), refresh cookies:

```bash
chmod +x refresh-cookies.sh
./refresh-cookies.sh
```

The script writes to `YTDLP_COOKIES_PATH`, and `docker-compose.yml` mounts that file into `py-service` as `/app/cookies/cookies.txt` (`YTDLP_COOKIES_FILE`).

## Future Plans

I'm letting go of Dart, and I'd like to write the whole code in Kotlin, so I'll be re-writing the whole thing in Kotlin using Kotlin Multiplatform and Compose Multiplatform to demonstrate how much I can extend the tech using KMP and CMP. There are still a lot of enhancements needed for this app, but I haven't worked in a long time. I'll leave this as is since it works from time to time, although I have to make sure that the YTDL piece is always updated to the latest version.
