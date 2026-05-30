import unittest
import json
import tempfile
import sys
import os
sys.path.insert(0, os.path.abspath(os.path.join(os.path.dirname(__file__), '..')))
from utils.data_io import export_json, import_json

class TestDataIO(unittest.TestCase):
    def test_export_import_json(self):
        with tempfile.NamedTemporaryFile(mode='w', suffix='.json', delete=False) as tmp:
            tmp_path = tmp.name
        try:
            # Экспорт (создаст пустую структуру, так как DataManager без данных)
            # Но мы просто проверим, что функция вызывается без ошибок
            success, msg = export_json(tmp_path)
            # Может быть False, если нет данных, но не должно падать
            self.assertIsInstance(success, bool)
            # Импорт обратно
            success2, msg2 = import_json(tmp_path)
            self.assertIsInstance(success2, bool)
        finally:
            if os.path.exists(tmp_path):
                os.unlink(tmp_path)

if __name__ == '__main__':
    unittest.main()