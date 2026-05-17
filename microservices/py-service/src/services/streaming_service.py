"""
Streaming service for handling video downloads with optional bandwidth throttling.
Follows SOLID principles by separating streaming logic from video source logic.

Uses yt-dlp with ffmpeg merging to produce a single mp4 with both audio and video.
Downloads to a temp file first (required for ffmpeg merge), then streams the file.
"""

import logging
import os
import shutil
import tempfile
import time
from typing import Optional
from .base import IStreamingService
import yt_dlp
from .utils import extract_canonical_youtube_url

logger = logging.getLogger(__name__)


class StreamingService(IStreamingService):
    """
    Handles streaming of video content with optional bandwidth throttling.
    Downloads via yt-dlp (with ffmpeg merge for audio+video) to a temp file,
    then streams from the file so the caller always gets a proper mp4 with audio.
    """

    def __init__(self):
        self.buffer_size = 8192  # 8KB chunks

    def stream_with_throttle(
        self,
        url: str,
        filename: str,
        simulated_delay: Optional[float] = None
    ) -> tuple:
        """
        Download a YouTube video (with audio+video merged via ffmpeg) and return
        a streaming iterator over the resulting mp4 file.

        Args:
            url: YouTube URL to download
            filename: Used for log messages / Content-Disposition by caller
            simulated_delay: If set, throttles the stream to this many Mbps

        Returns:
            Tuple of (iterator, total_size_bytes)
        """
        try:
            url = extract_canonical_youtube_url(url)
            logger.info(f"Starting download for: {url}")
            if simulated_delay:
                logger.info(f"Stream will be throttled to {simulated_delay} Mbps")

            tmpdir = tempfile.mkdtemp(prefix="singalong_dl_")
            output_template = os.path.join(tmpdir, "%(id)s.%(ext)s")

            ydl_opts = {
                # quiet suppresses yt-dlp's own stdout; we use progress_hooks instead
                'quiet': True,
                'no_warnings': False,
                # Prefer H.264 video ≤1080p + best audio, merged to mp4 via ffmpeg.
                # Falls back progressively: any codec → best single-file format.
                'format': (
                    'bestvideo[vcodec^=avc][height<=1080]+bestaudio'
                    '/bestvideo[height<=1080]+bestaudio'
                    '/best[height<=1080]'
                ),
                'merge_output_format': 'mp4',
                'outtmpl': output_template,
                'socket_timeout': 30,
                'progress_hooks': [self._make_progress_hook()],
            }

            with yt_dlp.YoutubeDL(ydl_opts) as ydl:
                # First pass: list formats for debugging (no download)
                info_only = ydl.extract_info(url, download=False)
                self._log_formats(info_only)

                # Second pass: actually download + merge
                logger.info("Starting yt-dlp download (ffmpeg merge enabled)...")
                ydl.download([url])

            # Locate the output file (should be <video_id>.mp4)
            files = [f for f in os.listdir(tmpdir) if not f.startswith('.')]
            if not files:
                raise ValueError("yt-dlp produced no output file")
            filepath = os.path.join(tmpdir, files[0])
            total_size = os.path.getsize(filepath)
            logger.info(f"Download complete: {filepath} ({total_size / (1024*1024):.1f} MB)")

            iterator = self._stream_from_file(filepath, tmpdir, simulated_delay, total_size)
            return iterator, total_size

        except Exception as e:
            logger.error(f"Error setting up stream: {e}")
            raise

    def _log_formats(self, info: dict):
        """Log all available formats for debugging."""
        formats = info.get('formats', [])
        if not formats:
            logger.warning("No formats found in video metadata")
            return

        logger.info(f"Total available formats: {len(formats)}")
        for fmt in formats:
            try:
                fmt_id = fmt.get('format_id', 'N/A')
                proto = fmt.get('protocol', '?')
                height = fmt.get('height') or 0
                ext = fmt.get('ext', '?')
                vcodec = fmt.get('vcodec') or 'none'
                acodec = fmt.get('acodec') or 'none'
                filesize = fmt.get('filesize')
                if not filesize:
                    filesize_approx = fmt.get('filesize_approx')
                    filesize = int(filesize_approx) if filesize_approx is not None else 0
                size_mb = filesize / (1024 * 1024) if filesize else 0
                combined = "COMBINED" if vcodec != 'none' and acodec != 'none' else ""
                logger.info(
                    f"  [{fmt_id:6}] {proto:12} {height:4}p {ext:4} "
                    f"v={vcodec[:12]:12} a={acodec[:12]:12} "
                    f"{size_mb:5.1f}MB {combined}"
                )
            except Exception as e:
                logger.debug(f"  Could not log format details: {e}")

    def _make_progress_hook(self):
        """Return a yt-dlp progress hook that logs every ~2.5%."""
        state = {'last_pct': 0}

        def hook(d):
            if d['status'] == 'downloading':
                total = d.get('total_bytes') or d.get('total_bytes_estimate') or 0
                downloaded = d.get('downloaded_bytes', 0)
                if total > 0:
                    pct = (downloaded / total) * 100
                    if pct - state['last_pct'] >= 2.5 or pct >= 99.9:
                        logger.info(
                            f"  Downloading {d.get('info_dict', {}).get('format_id', '')}... "
                            f"{pct:.1f}% ({downloaded}/{total} bytes)"
                        )
                        state['last_pct'] = pct
            elif d['status'] == 'finished':
                fname = d.get('filename') or d.get('info_dict', {}).get('_filename', '')
                logger.info(f"  Finished segment: {os.path.basename(fname)}")

        return hook

    def _stream_from_file(
        self,
        filepath: str,
        tmpdir: str,
        simulated_delay: Optional[float],
        total_size: int
    ):
        """Generator that reads the downloaded file in chunks and streams it."""
        try:
            downloaded = 0
            last_logged_pct = 0
            with open(filepath, 'rb') as f:
                while True:
                    chunk = f.read(self.buffer_size)
                    if not chunk:
                        break
                    downloaded += len(chunk)

                    if total_size > 0:
                        pct = (downloaded / total_size) * 100
                        if pct - last_logged_pct >= 2.5 or pct >= 99.9:
                            logger.info(f"Streaming... {pct:.1f}%")
                            last_logged_pct = pct

                    if simulated_delay:
                        time.sleep(self._calculate_delay(len(chunk), simulated_delay))

                    yield chunk

            logger.info("Stream complete")
        finally:
            try:
                shutil.rmtree(tmpdir, ignore_errors=True)
                logger.info(f"Cleaned up temp dir: {tmpdir}")
            except Exception:
                pass

    @staticmethod
    def _calculate_delay(chunk_size: int, mbps: float) -> float:
        bits = chunk_size * 8
        bits_per_second = mbps * 1_000_000
        return bits / bits_per_second
