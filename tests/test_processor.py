import pandas as pd
from datamonitor.processor import process_csv

def test_process_csv(tmp_path):
    # Create a temporary CSV file
    csv_file = tmp_path / "test.csv"
    pd.DataFrame({"a": [1, 2], "b": [3, 4]}).to_csv(csv_file, index=False)
    
    df = process_csv(str(csv_file))
    assert df is not None
    assert "a" in df.columns
