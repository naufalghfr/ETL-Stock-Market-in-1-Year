import sys
import time
from pathlib import Path

PROJECT_ROOT = Path(__file__).resolve().parent
sys.path.insert(0, str(PROJECT_ROOT))

from scripts.extract import extract_stock_data
from scripts.transform import transform_stock_data
from scripts.load import load_stock_data


TICKERS = ["AAPL", "GOOGL", "MSFT", "AMZN", "TSLA"]
PERIOD = "1y" 
RAW_DIR = PROJECT_ROOT / "data" / "raw"
PROCESSED_DIR = PROJECT_ROOT / "data" / "processed"


def run_pipeline() -> bool:
    raw_data = extract_stock_data(
        tickers=TICKERS,
        period=PERIOD,
        raw_dir=RAW_DIR,
    )

    if not raw_data:
        return False

    transformed_data = transform_stock_data(raw_dir=RAW_DIR)

    if not transformed_data:
        return False

    saved_files = load_stock_data(
        transformed_data=transformed_data,
        output_dir=PROCESSED_DIR,
    )

    if not saved_files:
        return False

    has_errors = any([
        len(raw_data) < len(TICKERS),
        len(transformed_data) < len(raw_data),
        len(saved_files) < len(transformed_data)
    ])

    return not has_errors


if __name__ == "__main__":
    run_pipeline()
