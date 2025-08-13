
from pathlib import Path
import pandas as pd

REQUIRED_EVENT_COLS = ["Date","Time","Ccy","Event","Importance","Consensus","Prior","Prob_Event"]

def read_events(path: Path) -> pd.DataFrame:
    df = pd.read_csv(path, dtype=str)
    for col in REQUIRED_EVENT_COLS:
        if col not in df.columns:
            df[col] = None
    # clean
    df["Prob_Event"] = pd.to_numeric(df["Prob_Event"], errors="coerce").fillna(1.0).clip(0,1)
    return df

def read_history(path: Path) -> pd.DataFrame:
    if not path or not Path(path).exists():
        return pd.DataFrame(columns=["Date","Ccy","Event","Consensus","Actual"])
    df = pd.read_csv(path, dtype=str)
    for col in ["Date","Ccy","Event","Consensus","Actual"]:
        if col not in df.columns:
            df[col] = None
    return df

def parse_percent(val: str):
    if val is None:
        return None
    s = str(val).replace("%","").replace(",","." ).strip()
    try:
        return float(s)/100.0
    except Exception:
        return None
