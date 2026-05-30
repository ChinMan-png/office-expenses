import os
import sys

if getattr(sys, 'frozen', False):
    # Запущено из скомпилированного EXE
    BASE_DIR = os.path.dirname(sys.executable)
else:
    # Запущено как скрипт
    BASE_DIR = os.path.dirname(os.path.abspath(__file__))

DATA_DIR = os.path.join(BASE_DIR, "data")
DATA_FILE = os.path.join(DATA_DIR, "data.json")
BACKUP_DIR = os.path.join(DATA_DIR, "backup")

os.makedirs(DATA_DIR, exist_ok=True)
os.makedirs(BACKUP_DIR, exist_ok=True)