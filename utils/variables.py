import dotenv
import os

dotenv.load_dotenv()
GEMINI_API_KEY = os.environ.get('GEMINI_API_KEY') or ''
COMPANNIES = os.environ.get('COMPANNIES_LIST') or ''