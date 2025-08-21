from flask import Flask, render_template, request, send_file, jsonify
import yt_dlp
import os
import uuid
import time
import logging
import threading

# Set up logging for debugging
logging.basicConfig(level=logging.DEBUG)

app = Flask(__name__)

# Ensure downloads directory exists
DOWNLOADS_DIR = "downloads"
if not os.path.exists(DOWNLOADS_DIR):
    os.makedirs(DOWNLOADS_DIR)

def delete_file_async(filepath):
    """Delete file in a background thread with retry logic."""
    max_attempts = 5
    for attempt in range(max_attempts):
        try:
            time.sleep(1)  # Initial delay to allow file release
            if os.path.exists(filepath):
                os.remove(filepath)
                logging.debug(f"Deleted file: {filepath} on attempt {attempt + 1}")
                break
        except PermissionError as e:
            logging.warning(f"Attempt {attempt + 1} failed to delete {filepath}: {str(e)}. Retrying...")
            if attempt == max_attempts - 1:
                logging.error(f"Failed to delete {filepath} after {max_attempts} attempts.")
        except Exception as e:
            logging.error(f"Unexpected error deleting {filepath}: {str(e)}")
            break

@app.route('/')
def index():
    # Render the main page
    return render_template('index.html')

@app.route('/get_formats', methods=['POST'])
def get_formats():
    url = request.form.get('url')
    if not url:
        logging.error("No URL provided")
        return jsonify({'error': 'Oops! No URL provided. Try pasting a YouTube link! 😿'}), 400

    try:
        # yt-dlp options to fetch metadata only
        ydl_opts = {
            'quiet': True,
            'skip_download': True,
            'format': 'bestvideo+bestaudio/best',
            'merge_output_format': 'mp4',
            'ffmpeg_location': 'C:\\ffmpeg\\ffmpeg.exe',  # Update to your exact FFmpeg path
            'noplaylist': True,
        }
        logging.debug(f"Fetching metadata for URL: {url}")
        with yt_dlp.YoutubeDL(ydl_opts) as ydl:
            info = ydl.extract_info(url, download=False)
            title = info.get('title', 'Video')
            formats = [
                {'format_id': f['format_id'], 'resolution': f.get('height', 'Unknown')}
                for f in info.get('formats', [])
                if f.get('ext') in ['mp4', 'webm'] and f.get('height') and f.get('vcodec') != 'none'
            ]
            logging.debug(f"Found formats: {formats}")
        if not formats:
            logging.error("No valid formats found")
            return jsonify({'error': 'No downloadable formats found. Try another video? 😺'}), 400
        return jsonify({'title': title, 'formats': formats})
    except Exception as e:
        logging.error(f"Error in get_formats: {str(e)}")
        return jsonify({'error': f'Uh-oh! Something went wrong with this link. Try another? 😜 ({str(e)})'}),
400

@app.route('/download', methods=['POST'])
def download():
    url = request.form.get('url')
    format_id = request.form.get('format_id')
    if not url or not format_id:
        logging.error("Missing URL or format_id")
        return jsonify({'error': 'Missing URL or format. Let’s try that again! 😎'}), 400

    try:
        # Generate unique filename
        filename = f"{uuid.uuid4()}.mp4"
        filepath = os.path.join(DOWNLOADS_DIR, filename)
        logging.debug(f"Downloading to: {filepath}")

        # yt-dlp options for downloading
        ydl_opts = {
            'format': f"{format_id}+bestaudio/best",
            'merge_output_format': 'mp4',
            'outtmpl': filepath,
            'ffmpeg_location': 'C:\\ffmpeg\\ffmpeg.exe',  # Update to your exact FFmpeg path
            'noplaylist': True,
            'postprocessors': [{
                'key': 'FFmpegVideoConvertor',
                'preferedformat': 'mp4',
            }],
        }
        with yt_dlp.YoutubeDL(ydl_opts) as ydl:
            ydl.download([url])

        # Check if file exists
        if not os.path.exists(filepath):
            logging.error(f"File not found: {filepath}")
            return jsonify({'error': 'Download failed! File not found. Try again? 😿'}), 500

        # Serve the file
        logging.debug(f"Serving file: {filepath}")
        response = send_file(filepath, as_attachment=True, download_name="video.mp4")
        
        
        threading.Thread(target=delete_file_async , args=(filepath,) , daemon=True).start()

     
        return response
    except Exception as e:
        logging.error(f"Error in download: {str(e)}")
        return jsonify({'error': f'Something broke! Maybe this video’s shy? 😿 ({str(e)})'}),
400

if __name__ == '__main__':
    app.run(debug=True)