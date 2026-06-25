import json
import sys
import os
from reasoning.smart_response import PLANT_KB

try:
    with open('data/knowledge_base.json', 'w', encoding='utf-8') as f:
        json.dump(PLANT_KB, f, ensure_ascii=False, indent=4)
    print("OK")
except Exception as e:
    print("Error:", e)
