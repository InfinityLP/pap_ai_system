import unittest
from vision.predict import verify_fruit_color

class TestVision(unittest.TestCase):
    def test_verify_fruit_color(self):
        import numpy as np
        from PIL import Image

        # Crear una imagen que sea completamente Naranja en el espectro HSV (ej: Naranja en RGB)
        # RGB(255, 165, 0) es naranja
        orange_array = np.full((100, 100, 3), (255, 165, 0), dtype=np.uint8)
        orange_image = Image.fromarray(orange_array)

        # Crear una imagen completamente Azul (para forzar fallo de validación de color)
        blue_array = np.full((100, 100, 3), (0, 0, 255), dtype=np.uint8)
        blue_image = Image.fromarray(blue_array)

        # Test 1: Naranja real -> El validador debe dar 1.0
        score_orange = verify_fruit_color("orange", orange_image)
        self.assertGreaterEqual(score_orange, 1.0)

        # Test 2: Azul -> El validador debe penalizar y dar 0.2
        score_blue = verify_fruit_color("orange", blue_image)
        self.assertEqual(score_blue, 0.2)

if __name__ == '__main__':
    unittest.main()
