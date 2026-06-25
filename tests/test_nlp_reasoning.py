import unittest
import re
from nlp.intent_model import detect_intent
from reasoning.smart_response import _clean_wiki_text, generate_response

class TestNLPReasoning(unittest.TestCase):
    def test_intent_detection(self):
        self.assertEqual(detect_intent("hola"), "saludo")
        self.assertEqual(detect_intent("olá"), "saludo")
        self.assertEqual(detect_intent("beneficios"), "beneficios")

    def test_regex_cleaner(self):
        dirty_text = "La manzana[1] (Malus domestica)[2] es una fruta pomácea comestible."
        clean_text = _clean_wiki_text(dirty_text)
        self.assertNotIn("[1]", clean_text)
        self.assertNotIn("[2]", clean_text)
        self.assertNotIn("(Malus domestica)", clean_text)
        self.assertEqual("La manzana  es una fruta pomácea comestible.", clean_text)

if __name__ == '__main__':
    unittest.main()
