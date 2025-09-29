import os
import pickle
import logging
from config import CACHE_FILE

logging.basicConfig(level=logging.INFO, format="%(asctime)s [%(levelname)s] %(message)s")

def load_cache():
    if os.path.exists(CACHE_FILE):
        with open(CACHE_FILE, "rb") as f:
            logging.info("Loading cache from Pickle file")
            return pickle.load(f)
    logging.info("Cache file not found, starting fresh")
    return {}

def save_cache(cache):
    with open(CACHE_FILE, "wb") as f:
        logging.info("Cache saved to Pickle file")
        pickle.dump(cache, f)
        
