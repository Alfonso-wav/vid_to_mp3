import os
import urllib.parse
from flask import Flask, request, jsonify, send_from_directory, render_template
from moviepy import VideoFileClip

template_dir = os.path.abspath(os.path.join(os.path.dirname(__file__), '..', 'templates'))
app = Flask(__name__, template_folder=template_dir)

UPLOAD_FOLDER = 'uploads'
OUTPUT_FOLDER = '../outputs'

os.makedirs(UPLOAD_FOLDER, exist_ok=True)
os.makedirs(OUTPUT_FOLDER, exist_ok=True)

# Formatos permitidos y mime types
FORMATOS_PERMITIDOS = {
    'mp3': 'audio/mpeg',
    'wav': 'audio/wav',
    'ogg': 'audio/ogg'
}

def convertir_video_a_audio(video_path, output_path, formato):
    try:
        video = VideoFileClip(video_path)
        audio = video.audio
        if audio:
            audio.write_audiofile(output_path)
            audio.close()
            video.close()
            return True, "Conversión exitosa."
        else:
            video.close()
            return False, "El video no tiene audio."
    except Exception as e:
        return False, f"Error durante conversión: {e}"

@app.route('/')
def index():
    return render_template('index.html')

@app.route('/upload', methods=['POST'])
def upload_video():
    if 'videos' not in request.files:
        return jsonify({"success": False, "mensaje": "No se encontraron archivos de video."})

    videos = request.files.getlist('videos')

    if len(videos) == 0:
        return jsonify({"success": False, "mensaje": "No se seleccionaron archivos."})

    formato = request.form.get('formato', 'mp3').lower()
    if formato not in FORMATOS_PERMITIDOS:
        return jsonify({"success": False, "mensaje": f"Formato '{formato}' no soportado."})

    resultados = []

    for video_file in videos:
        video_path = os.path.join(UPLOAD_FOLDER, video_file.filename)
        video_file.save(video_path)

        base_name = os.path.splitext(video_file.filename)[0]
        output_audio = f"{base_name}.{formato}"
        output_path = os.path.join(OUTPUT_FOLDER, output_audio)

        ok, mensaje = convertir_video_a_audio(video_path, output_path, formato)
        os.remove(video_path)

        if ok and os.path.exists(output_path):
            safe_filename = urllib.parse.quote(output_audio)
            resultados.append({
                "filename": video_file.filename,
                "success": True,
                "mensaje": mensaje,
                "audio_url": f"/download/{safe_filename}",
                "formato": formato
            })
        else:
            resultados.append({
                "filename": video_file.filename,
                "success": False,
                "mensaje": mensaje
            })

    return jsonify({"resultados": resultados})

@app.route('/download/<path:filename>')
def download_file(filename):
    filename = urllib.parse.unquote(filename)
    ext = filename.split('.')[-1].lower()
    mimetype = FORMATOS_PERMITIDOS.get(ext, 'application/octet-stream')
    file_path = os.path.join(OUTPUT_FOLDER, filename)
    if not os.path.exists(file_path):
        return "Archivo no encontrado", 404
    return send_from_directory(OUTPUT_FOLDER, filename, as_attachment=True, mimetype=mimetype)

if __name__ == '__main__':
    app.run(debug=True)
