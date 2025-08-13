
from typing import Optional
import math

def exp_move_from_importance(importance: str) -> float:
    # Heurystyka (w % 1d abs move)
    return {"High": 1.0, "Medium": 0.6, "Low": 0.3}.get(str(importance), 0.6)

def exp_move_hist_placeholder(pair: str) -> float:
    # TODO: podłącz RD Library / RHistory i policz sigma z dziennych zwrotów.
    return 1.0

def spot_cone_estimator_placeholder(series=None) -> Optional[float]:
    """
    TODO: Automatyczna analiza 'spot cone' z rozkładu prawdopodobieństw ruchu kursu.
    Zwróć np. (delta, p) lub rozkład kwantyli. Na razie miejsce na implementację.
    """
    return None
