import io
import os
import sys
import tempfile
import unittest
from unittest import mock

sys.path.insert(0, os.path.join(os.path.dirname(__file__), '..', 'src'))
import app as A  # noqa: E402


def conversion_falsa(video_path, output_path, formato):
    with open(output_path, 'wb') as f:
        f.write(b'audio')
    return True, 'ok'


class Descargas(unittest.TestCase):
    def setUp(self):
        carpeta = tempfile.TemporaryDirectory()
        self.addCleanup(carpeta.cleanup)
        self.salida = os.path.join(carpeta.name, 'a', 'outputs')
        self.subidas = os.path.join(carpeta.name, 'a', 'uploads')
        os.makedirs(self.salida)
        os.makedirs(self.subidas)
        for nombre, valor in (('OUTPUT_FOLDER', self.salida), ('UPLOAD_FOLDER', self.subidas),
                              ('convertir_video_a_audio', conversion_falsa)):
            parche = mock.patch.object(A, nombre, valor)
            parche.start()
            self.addCleanup(parche.stop)
        self.cliente = A.app.test_client()

    def subir(self, nombre):
        r = self.cliente.post('/upload', data={'videos': (io.BytesIO(b'video'), nombre), 'formato': 'mp3'})
        return r.get_json()['resultados'][0]

    def test_lo_convertido_se_puede_descargar(self):
        for nombre in ('normal.mp4', 'mi vídeo.mp4', '100%25 real.mp4'):
            with self.subTest(nombre):
                with self.cliente.get(self.subir(nombre)['audio_url']) as r:
                    self.assertEqual((r.status_code, r.data), (200, b'audio'))

    def test_no_escribe_fuera_de_la_carpeta(self):
        self.subir('../../fuera.mp4')
        self.assertEqual(os.listdir(self.salida), ['fuera.mp3'])
        self.assertEqual(os.listdir(self.subidas), [])

    def test_nombre_seguro(self):
        self.assertEqual(A.nombre_seguro(r'C:\videos\a:b.mp4'), 'a_b')
        self.assertEqual(A.nombre_seguro('...'), 'audio')

    def test_descarga_inexistente(self):
        self.assertEqual(self.cliente.get('/download/nada.mp3').status_code, 404)


if __name__ == '__main__':
    unittest.main()
