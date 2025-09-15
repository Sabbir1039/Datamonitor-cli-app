import time
import logging
import os
from watchdog.observers import Observer
from watchdog.events import FileSystemEventHandler
from .utils import (
    is_csv_file,              # check if a file is csv or not
    calculate_file_hash,      # get file hash for checking processed file not called again
    get_filename_and_dirname, # Extracts directory and filename from event
    wait_for_file_stability   # Waits for file to finish writing before processing
    )
from .processor import process_csv


logger = logging.getLogger(__name__)



class CSVHandler(FileSystemEventHandler):
    """Handles new/modified CSV files."""

    processed_files = set()

    def _process_file_event(self, event, event_type) -> None:
        """Common method to process file creation/modification events."""
        
        if not event.is_directory and is_csv_file(event.src_path):
            logger.info(f"[EVENT] {event_type} file detected: {event.src_path}")

            # Wait for file to become stable before processing
            if not wait_for_file_stability(event.src_path):
                logger.warning(f"File {event.src_path} did not stabilize in time, skipping processing")
                return

            dir_name, filename = get_filename_and_dirname(event)
            hashed_file = calculate_file_hash(event.src_path)

            if hashed_file not in self.processed_files:
                df = process_csv(event.src_path)
                if df is not None:
                    save_processed_csv(df, dir_name, filename)
                    self.processed_files.add(hashed_file)
                else:
                    logger.error(f"Failed to process file: {event.src_path}")
            else:
                logger.warning(f"File is already processed: {event.src_path}")

    def on_modified(self, event) -> None:
        """Handle file modification events."""
        self._process_file_event(event, "Modified")

    def on_created(self, event) -> None:
        """Handle file creation events."""
        self._process_file_event(event, "New")

def save_processed_csv(df, data_dir, filename="processed_data.csv"):
    try:
        dir_path = os.path.join(data_dir, "processed_data")
        os.makedirs(dir_path, exist_ok=True)

        filename = f"processed_{filename}"

        file_path = os.path.join(dir_path, filename)
        df.to_csv(file_path, index=False)

        logger.info(f"Processed data saved to {file_path}")
    except Exception as e:
        logger.warning(f"Error occured saving processed data at {file_path}")

def watch_directory(path: str):
    """Start watching a directory for CSV file changes."""
    event_handler = CSVHandler()
    observer = Observer()
    observer.schedule(event_handler, path, recursive=False)
    try:
        observer.start()
        logger.info(f"Watching directory: {path}")
    except Exception as e:
        logger.error(f"Failed to start observer for directory {path}: {e}")
        raise

    try:
        while True:
            time.sleep(1)
    except KeyboardInterrupt:
        logger.info("Keyboard interrupt detected, stopping...")
        observer.stop()
    except Exception as e:
        logger.error(f"Unexpected error: {e}", exc_info=True)
    finally:
        observer.stop()
        observer.join()
        logger.info("Observer stopped and cleaned up properly.")

