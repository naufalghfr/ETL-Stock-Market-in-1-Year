from pathlib import Path
import numpy as np
import pandas as pd


def standardize_date_column(df: pd.DataFrame) -> pd.DataFrame:
    if "Date" not in df.columns:
        if df.index.name == "Date":
            df = df.reset_index()
        else:
            return None

    df["Date"] = pd.to_datetime(df["Date"], utc=True).dt.tz_localize(None)
    df["Date"] = df["Date"].dt.strftime("%Y-%m-%d")
    df["Date"] = pd.to_datetime(df["Date"])

    df = df.set_index("Date")
    df.index.name = "Date"

    return df


def remove_duplicates(df: pd.DataFrame) -> pd.DataFrame:
    df = df[~df.index.duplicated(keep="first")]

    return df


def handle_missing_values(df: pd.DataFrame) -> pd.DataFrame:
    missing_before = df.isnull().sum().sum()

    price_columns = ["Open", "High", "Low", "Close"]
    existing_price_cols = [col for col in price_columns if col in df.columns]

    if existing_price_cols:
        df[existing_price_cols] = (
            df[existing_price_cols]
            .ffill()
            .bfill()
        )

    if "Volume" in df.columns:
        df["Volume"] = df["Volume"].fillna(0)

    other_numeric = df.select_dtypes(include=[np.number]).columns.tolist()
    other_numeric = [col for col in other_numeric if col not in existing_price_cols and col != "Volume"]
    if other_numeric:
        df[other_numeric] = df[other_numeric].ffill().bfill()

    missing_after = df.isnull().sum().sum()
    handled = missing_before - missing_after 

    return df


def enforce_data_types(df: pd.DataFrame) -> pd.DataFrame:
    price_columns = ["Open", "High", "Low", "Close"]
    for col in price_columns:
        if col in df.columns:
            df[col] = df[col].astype(np.float64)

    if "Volume" in df.columns:
        df["Volume"] = df["Volume"].astype(np.int64)

    return df


def select_and_order_columns(df: pd.DataFrame, ticker: str) -> pd.DataFrame:
    standard_columns = ["Open", "High", "Low", "Close", "Volume"]
    existing_columns = [col for col in standard_columns if col in df.columns]

    df = df[existing_columns].copy()
    df["Ticker"] = ticker

    return df


def transform_single_ticker(df: pd.DataFrame, ticker: str) -> pd.DataFrame | None:
    try:
        df = standardize_date_column(df)
        df = remove_duplicates(df)
        df = handle_missing_values(df)
        df = enforce_data_types(df)
        df = select_and_order_columns(df, ticker)
        df = df.sort_index()

        return df

    except Exception as e:
        return None


def transform_stock_data(
    raw_dir: str | Path = "data/raw",
) -> dict[str, pd.DataFrame]:

    raw_path = Path(raw_dir)

    if not raw_path.exists():
        return {}

    raw_files = sorted(raw_path.glob("raw_*.csv"))

    if not raw_files:
        return {}

    results: dict[str, pd.DataFrame] = {}


    for file_path in raw_files:
        ticker = file_path.stem.removeprefix("raw_")

        try:
            df = pd.read_csv(file_path)
            cleaned_df = transform_single_ticker(df, ticker)
        except Exception:
            cleaned_df = None

        if cleaned_df is not None:
            results[ticker] = cleaned_df

    return results

if __name__ == "__main__":
    data = transform_stock_data("data/raw")
    for ticker, df in data.items():
        print(df.head())
        print(df.info())