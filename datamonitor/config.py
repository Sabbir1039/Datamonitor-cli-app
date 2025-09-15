# Central place for configuration
import os

# Default directory to watch
DATA_DIR = os.path.join(os.getcwd(), "data")

# Default directory to save processed files
PROCESSED_DIR = os.path.join(DATA_DIR, "processed_data")

# File types to monitor
WATCH_EXTENSIONS = ['.csv']

# Sleep times / debounce
FILE_CHECK_SLEEP = 2  # seconds
