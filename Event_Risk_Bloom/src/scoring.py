
from typing import Dict
def recentness_score(flag: str) -> float:
    return {"High": 1.0, "Medium": 0.5, "Low": 0.2}.get(str(flag), 0.5)

def exposure_norm_from_band(band: str) -> float:
    # Prosty heurystyczny mapping na 0..1
    if not band: return 0.5
    if "50" in band or "25" in band: return 1.0
    if "20" in band or "15" in band: return 0.7
    return 0.5

def score_row(weights: Dict[str,float], exposure_norm: float, exp_move_pct: float, prob: float, recentness: float) -> int:
    s = (
        weights["exposure"]  * exposure_norm +
        weights["exp_move"]  * ( (exp_move_pct or 1.0) / 2.0 ) +  # skala 0..1 przy założeniu 0-2%
        weights["prob"]      * prob +
        weights["recentness"]* recentness
    )
    return int(round(100*s, 0))
