# from flask import Flask, render_template, request, send_from_directory
# import yt_dlp
# import os
# import re

# app = Flask(__name__)

# DOWNLOAD_FOLDER = "downloads"
# os.makedirs(DOWNLOAD_FOLDER, exist_ok=True)

# def safe_filename(name):
#     return re.sub(r'[\\/*?:"<>|]', "", name)

# @app.route("/", methods=["GET", "POST"])
# def index():
#     message = ""
#     filename = ""

#     if request.method == "POST":
#         url = request.form.get("url", "").strip()

#         if not url:
#             return render_template("index.html", message="URL is required")

#         ydl_opts = {
#             "format": "bv*+ba/best",
#             "outtmpl": os.path.join(DOWNLOAD_FOLDER, "%(title)s.%(ext)s"),
#             "merge_output_format": "mp4",

#             # ✅ CORRECT FORMAT
#             "js_runtimes": {
#                 "node": {}
#             },

#             "retries": 10,
#             "fragment_retries": 10,
#             "quiet": True,
#             "noplaylist": True,
#         }

#         try:
#             with yt_dlp.YoutubeDL(ydl_opts) as ydl:
#                 info = ydl.extract_info(url, download=True)
#                 title = safe_filename(info.get("title", "video"))
#                 filename = f"{title}.mp4"
#                 message = "Download completed"

#         except Exception as e:
#             message = f"Download failed: {str(e)}"

#     return render_template("index.html", message=message, filename=filename)

# @app.route("/download/<path:filename>")
# def download_file(filename):
#     return send_from_directory(DOWNLOAD_FOLDER, filename, as_attachment=True)

# if __name__ == "__main__":
#     app.run(debug=True)

from flask import Flask, render_template, request, send_from_directory, jsonify
import yt_dlp
import os
import re

app = Flask(__name__)

DOWNLOAD_FOLDER = "downloads"
os.makedirs(DOWNLOAD_FOLDER, exist_ok=True)

# Global progress (simple single-user version)
progress_data = {
    "percent": 0,
    "status": "idle"
}

def safe_filename(name):
    return re.sub(r'[\\/*?:"<>|]', "", name)

def progress_hook(d):
    if d["status"] == "downloading":
        total = d.get("total_bytes") or d.get("total_bytes_estimate")
        downloaded = d.get("downloaded_bytes", 0)
        if total:
            progress_data["percent"] = int(downloaded * 100 / total)
            progress_data["status"] = "downloading"

    elif d["status"] == "finished":
        progress_data["percent"] = 100
        progress_data["status"] = "finished"

@app.route("/", methods=["GET", "POST"])
def index():
    message = ""
    filename = ""
    details = {}

    if request.method == "POST":
        url = request.form.get("url", "").strip()
        if not url:
            return render_template("index.html", message="URL is required")

        # Reset progress
        progress_data["percent"] = 0
        progress_data["status"] = "starting"

        ydl_opts = {
            "format": "bv*+ba/best",
            "outtmpl": os.path.join(DOWNLOAD_FOLDER, "%(title)s.%(ext)s"),
            "merge_output_format": "mp4",

            # Progress
            "progress_hooks": [progress_hook],

            # Stability
            "retries": 10,
            "fragment_retries": 10,
            "quiet": True,
            "no_warnings": True,
            "noplaylist": True,
        }

        try:
            with yt_dlp.YoutubeDL(ydl_opts) as ydl:
                info = ydl.extract_info(url, download=True)

                # ✅ ALWAYS use yt-dlp's final filepath (no guessing)
                final_file = info["requested_downloads"][0]["filepath"]
                filename = os.path.basename(final_file)

                details = {
                    "title": info.get("title"),
                    "resolution": f"{info.get('width')}x{info.get('height')}",
                    "fps": info.get("fps"),
                    "video_codec": info.get("vcodec"),
                    "audio_codec": info.get("acodec"),
                    "duration": round(info.get("duration", 0) / 60, 2),
                    "bitrate_kbps": round(info.get("tbr") or 0, 2),
                    "filesize_mb": round(os.path.getsize(final_file) / (1024 * 1024), 2),
                }

                message = "Download completed"

        except Exception as e:
            message = f"Download failed: {str(e)}"

    return render_template(
        "index.html",
        message=message,
        filename=filename,
        details=details
    )

@app.route("/progress")
def progress():
    return jsonify(progress_data)

@app.route("/download/<path:filename>")
def download_file(filename):
    return send_from_directory(DOWNLOAD_FOLDER, filename, as_attachment=True)

if __name__ == "__main__":
    app.run(debug=True)
