import pandas as pd
import logging

logger = logging.getLogger(__name__)

def process_csv(file_path: str):
    """
    Process a CSV file and return cleaned DataFrame.
    Modify this function to include your own business logic.
    """
    try:
        df = pd.read_csv(file_path, index_col=0)
        logger.info(f"Loaded {len(df)} rows from {file_path}")
        
        # Example cleaning step: drop empty rows
        # df.dropna(how="all", inplace=True)
        df.dropna(inplace=True)
        df.drop_duplicates(inplace=True)

        logger.info(f"Processed data from {file_path}")
        return df
    except Exception as e:
        logger.info(f"Failed to process {file_path}: {e}")
        return None
