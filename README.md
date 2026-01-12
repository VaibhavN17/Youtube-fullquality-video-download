# Flask yt-dlp Video Downloader

A simple Flask-based web application to download videos using **yt-dlp**, with real-time download progress, video details, and a direct download button.

This project is intended for **personal and educational use**.

---

## Features

- Download videos from supported platforms via URL
- Best available video + audio merged into MP4
- Real-time download progress (polling-based)
- Displays video metadata:
  - Title
  - Resolution
  - FPS
  - Video & audio codec
  - Duration
  - Bitrate
  - File size
- Safe filename handling
- Direct download link after completion

---

## Tech Stack

- **Backend:** Python, Flask
- **Downloader:** yt-dlp
- **Frontend:** HTML (Jinja2 templates)
- **Progress Tracking:** yt-dlp progress hooks + JSON API

---

## Project Structure

s