
import re
from typing import Optional
import pandas as pd
from .io_utils import parse_percent

def simplify_event_name(name: str) -> str:
    if not name: return ""
    s = name.lower().strip()
    s = re.sub(r"\(.*?\)", "", s)  # remove parenthesis
    s = re.sub(r"\s+", " ", s)
    # keep key tokens
    return s

def compute_bias(history: pd.DataFrame, ccy: str, event_name: str, max_abs_pct: float = 3.0) -> Optional[float]:
    """
    Szacuje przeciętny błąd konsensusu (bias) dla danej waluty i typu wydarzenia:
    bias ≈ median( (Actual - Consensus) / |Consensus| )  z dostępnej historii.
    Zwraca wartość w % (np. -0.01 = -1%), ograniczoną do ±max_abs_pct.
    Jeśli brak danych lub brak numerycznych consensus/actual -> None.
    """
    if history is None or history.empty:
        return None
    ev_key = simplify_event_name(event_name)
    hist = history.copy()
    hist = hist[(hist["Ccy"] == ccy) & (hist["Event"].str.lower().str.contains(ev_key, na=False))]
    if hist.empty:
        return None

    surprises = []
    for _, row in hist.iterrows():
        c = parse_percent(row.get("Consensus"))
        a = parse_percent(row.get("Actual"))
        if c is None or a is None or c == 0:
            continue
        surprises.append( (a - c) / abs(c) )

    if not surprises:
        return None

    bias = float(pd.Series(surprises).median())
    # clamp
    bias = max(min(bias, max_abs_pct/100.0), -max_abs_pct/100.0)
    return bias
