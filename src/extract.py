import os
from moviepy import VideoFileClip  # CORREGIDO: import correcto

# Ruta base del proyecto (donde está este script)
BASE_DIR = os.path.dirname(os.path.abspath(__file__))

# Pedir nombre de la subcarpeta dentro de 'videos/'
nombre_carpeta = input("Introduce el nombre de la carpeta de videos: ").strip()

# Construir rutas absolutas
carpeta_videos = os.path.abspath(os.path.join(BASE_DIR, '..', 'data', 'videos', nombre_carpeta))
carpeta_salida = os.path.abspath(os.path.join(BASE_DIR, '..', 'data', 'audios', nombre_carpeta))

# Verificar que la carpeta de videos existe
if not os.path.isdir(carpeta_videos):
    print(f"❌ La carpeta '{carpeta_videos}' no existe.")
    exit()

# Crear la carpeta de salida si no existe
os.makedirs(carpeta_salida, exist_ok=True)

# Extensiones de vídeo válidas
extensiones_validas = ('.mp4', '.avi', '.mov', '.mkv')

# Recorrer los archivos en la carpeta de vídeos
for archivo in os.listdir(carpeta_videos):
    if archivo.lower().endswith(extensiones_validas):
        ruta_video = os.path.join(carpeta_videos, archivo)
        nombre_sin_extension = os.path.splitext(archivo)[0]
        ruta_mp3 = os.path.join(carpeta_salida, f'{nombre_sin_extension}.mp3')

        try:
            print(f'🎬 Extrayendo audio de {archivo}...')
            clip = VideoFileClip(ruta_video)
            audio = clip.audio
            audio.write_audiofile(ruta_mp3)
            audio.close()
            clip.close()
            print(f'✅ Guardado: {ruta_mp3}')
        except Exception as e:
            print(f'⚠️ Error procesando {archivo}: {e}')

# Mostrar los audios generados
print("\n🎧 Audios generados:")
for archivo in os.listdir(carpeta_salida):
    if archivo.lower().endswith('.mp3'):
        ruta_relativa = os.path.relpath(os.path.join(carpeta_salida, archivo), BASE_DIR)
        print(f"- {ruta_relativa}")
