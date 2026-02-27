import os

BASE_DIR = os.path.dirname(os.path.abspath(__file__))
TEMPLATE_DIR = os.path.join(BASE_DIR, 'templates')
DB_PATH = os.path.join(BASE_DIR, "voters.db")
STORAGE_DIR = os.path.join(BASE_DIR, "storage")
ID_CARDS_DIR = os.path.join(BASE_DIR, "id_cards")
