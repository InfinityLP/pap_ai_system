import pytest
import re
from nlp.intent_model import detect_intent
from reasoning.smart_response import _clean_wiki_text, generate_response

def test_intent_detection():
    assert detect_intent("hola", "ES") == "saludo"
    assert detect_intent("olá", "PT") == "saludo"
    assert detect_intent("cuales son los beneficios", "ES") == "beneficios"

def test_regex_cleaner():
    dirty_text = "La manzana[1] (Malus domestica)[2] es una fruta pomácea comestible."
    clean_text = _clean_wiki_text(dirty_text)
    assert "[1]" not in clean_text
    assert "[2]" not in clean_text
    assert "(Malus domestica)" not in clean_text
    assert "La manzana  es una fruta pomácea comestible." == clean_text
