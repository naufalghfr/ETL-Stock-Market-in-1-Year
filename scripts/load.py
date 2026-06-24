import time
from pathlib import Path
import pandas as pd


def load_single_ticker(
    df: pd.DataFrame,
    ticker: str,
    output_dir: Path,
) -> bool:

    output_file = output_dir / f"clean_saham_{ticker}.csv"
    start_time = time.time()
    df.to_csv(output_file, index=True)
    elapsed = time.time() - start_time

    return True



def load_stock_data(
    transformed_data: dict[str, pd.DataFrame],
    output_dir: str | Path = "data/processed",
) -> dict[str, str]:

    output_path = Path(output_dir)
    output_path.mkdir(parents=True, exist_ok=True)

    saved_files: dict[str, str] = {}
    success_count = 0
    fail_count = 0

    for i, (ticker, df) in enumerate(transformed_data.items(), start=1):
        if load_single_ticker(df, ticker, output_path):
            file_path = output_path / f"clean_saham_{ticker}.csv"
            saved_files[ticker] = str(file_path)
            success_count += 1
        else:
            fail_count += 1

    return saved_files


if __name__ == "__main__":
    from transform import transform_stock_data
    transformed = transform_stock_data("data/raw")
    saved = load_stock_data(transformed, "data/processed")
