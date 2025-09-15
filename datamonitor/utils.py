import os
import logging
import hashlib
import time
from .config import FILE_CHECK_SLEEP

def setup_logging():
    logging.basicConfig(
        level=logging.INFO,
        format='%(asctime)s - %(name)s - %(levelname)s - %(message)s',
        handlers= [
            logging.FileHandler('datamonitor-logs.log'),
            logging.StreamHandler()
        ]
    )
    return logging.getLogger(__name__)

logger = logging.getLogger(__name__)

def is_csv_file(path: str) -> bool:
    """Check if a file is a CSV file based on extension."""
    return os.path.isfile(path) and path.lower().endswith(".csv")

def calculate_file_hash(file_path: str):
    hash_algo = hashlib.sha256()
    with open(file_path, "rb") as f:
        for chunk in iter(lambda: f.read(8192), b""):
            hash_algo.update(chunk)
    return hash_algo.hexdigest()

def get_filename_and_dirname(event):
    dir_name = os.path.dirname(event.src_path)
    file_name = os.path.basename(event.src_path)
    return dir_name, file_name

def wait_for_file_stability(file_path: str, timeout: int = 10, check_interval: int | None = None) -> bool:
    """
    Wait for a file to become stable (not being written to).
    
    Args:
        file_path (str): Path to the file to check
        timeout (int): Maximum time to wait in seconds
        check_interval (int): Interval between checks in seconds (uses FILE_CHECK_SLEEP if None)
    
    Returns:
        bool: True if file is stable, False if timeout reached
    """
    if check_interval is None:
        check_interval = FILE_CHECK_SLEEP
    
    initial_size = -1
    elapsed_time = 0
    
    while elapsed_time < timeout:
        try:
            # Check if file exists and get its size
            if not os.path.exists(file_path):
                logger.debug(f"File {file_path} does not exist yet, waiting...")
                time.sleep(check_interval)
                elapsed_time += check_interval
                continue
                
            current_size = os.path.getsize(file_path)
            
            # If file size hasn't changed since last check, it's likely stable
            if current_size == initial_size and initial_size != -1:
                logger.debug(f"File {file_path} is stable (size: {current_size} bytes)")
                return True
                
            initial_size = current_size
            logger.debug(f"File {file_path} size: {current_size} bytes, waiting for stability...")
            time.sleep(check_interval)
            elapsed_time += check_interval
            
        except OSError as e:
            logger.warning(f"Error checking file {file_path}: {e}")
            time.sleep(check_interval)
            elapsed_time += check_interval
        except Exception as e:
            logger.error(f"Unexpected error while waiting for file stability: {e}")
            return False
    
    logger.warning(f"Timeout waiting for file stability: {file_path}")
    return False