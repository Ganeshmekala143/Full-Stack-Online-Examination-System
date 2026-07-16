import os
from pathlib import Path
from dotenv import load_dotenv
from pymongo import MongoClient

# Load environment variables from the root .env file
BASE_DIR = Path(__file__).resolve().parent.parent
env_path = BASE_DIR / '.env'
load_dotenv(dotenv_path=env_path)

MONGODB_URI = os.getenv("MONGODB_URI")
if not MONGODB_URI:
    # Fallback to local or default if env is missing
    MONGODB_URI = "mongodb://localhost:27017/"

# Initialize Mongo Client
# Connect to 'online_examination_system' database
client = MongoClient(MONGODB_URI)
db = client['online_examination_system']

# Export collections
students_col = db['students']
exams_col = db['exams']
questions_col = db['questions']
submissions_col = db['submissions']
results_col = db['results']

def get_next_id(collection, id_field, start_id):
    """
    Finds the maximum value of id_field in the given collection and returns max + 1.
    If the collection is empty, returns start_id.
    """
    last_doc = collection.find_one(sort=[(id_field, -1)])
    if last_doc and id_field in last_doc:
        try:
            return int(last_doc[id_field]) + 1
        except (ValueError, TypeError):
            pass
    return start_id
