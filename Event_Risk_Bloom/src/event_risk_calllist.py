
import argparse
from pathlib import Path
from datetime import datetime, timedelta
import json
import pandas as pd

from .io_utils import read_events, read_history, parse_percent
from .bias import compute_bias, simplify_event_name
from .expmove import exp_move_from_importance
from .scoring import recentness_score, exposure_norm_from_band, score_row

def load_segments(path: Path):
    segs = json.loads(Path(path).read_text(encoding="utf-8"))
    by_ccy = {}
    for s in segs:
        by_ccy.setdefault(s["ccy"], []).append(s)
    return by_ccy

def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--events", type=str, default=str(Path(__file__).resolve().parents[1] / "data" / "events_sample.csv"))
    ap.add_argument("--history", type=str, default=str(Path(__file__).resolve().parents[1] / "data" / "events_history_sample.csv"))
    ap.add_argument("--segments", type=str, default=str(Path(__file__).resolve().parents[1] / "config" / "segments.json"))
    ap.add_argument("--config", type=str, default=str(Path(__file__).resolve().parents[1] / "config" / "config.json"))
    ap.add_argument("--outdir", type=str, default=str(Path(__file__).resolve().parents[1] / "output"))
    args = ap.parse_args()

    cfg = json.loads(Path(args.config).read_text(encoding="utf-8"))
    weights = cfg["weights"]
    call_lead = int(cfg.get("call_lead_minutes", 30))
    default_exp_move_pct = float(cfg.get("default_expected_move_pct", 1.0))
    max_bias_abs_pct = float(cfg.get("max_bias_abs_pct", 3.0))

    events = read_events(Path(args.events))
    history = read_history(Path(args.history))
    segments_by_ccy = load_segments(Path(args.segments))

    rows = []
    for _, ev in events.iterrows():
        ccy = str(ev["Ccy"])
        if ccy not in segments_by_ccy:
            continue

        # Expected Move (heurystyka na teraz)
        exp_move_pct = exp_move_from_importance(ev.get("Importance")) or default_exp_move_pct

        # Bias vs consensus
        bias = compute_bias(history, ccy, ev.get("Event", ""), max_abs_pct=max_bias_abs_pct)
        consensus_pct = parse_percent(ev.get("Consensus"))
        prior_pct = parse_percent(ev.get("Prior"))
        adj_forecast_text = None
        if consensus_pct is not None and bias is not None:
            adj_val = (1.0 + bias) * consensus_pct
            adj_forecast_text = f"Konsensus: {round(consensus_pct*100,2)}%, bias: {round(bias*100,2)}% → nasza projekcja: {round(adj_val*100,2)}%"
        elif consensus_pct is not None:
            adj_forecast_text = f"Konsensus: {round(consensus_pct*100,2)}% (brak estymacji biasu)"
        elif prior_pct is not None:
            adj_forecast_text = f"Poprzednio: {round(prior_pct*100,2)}% (brak konsensusu)"
        else:
            adj_forecast_text = "Brak danych liczbowych (CPI, Retail, itd.)"

        prob_event = float(ev.get("Prob_Event", 1.0) or 1.0)

        # Kiedy dzwonić
        dt_str = f"{ev['Date']} {ev['Time']}"
        try:
            dt = datetime.strptime(dt_str, "%Y-%m-%d %H:%M")
        except Exception:
            dt = datetime.strptime(str(ev["Date"]), "%Y-%m-%d")
            dt = dt.replace(hour=9, minute=0)
        call_time = dt - timedelta(minutes=call_lead)

        for seg in segments_by_ccy[ccy]:
            exposure_norm = exposure_norm_from_band(seg.get("exposure_band"))
            recent = recentness_score(seg.get("recentness","Medium"))
            score = score_row(weights, exposure_norm, exp_move_pct, prob_event, recent)

            rec_sentence = (
                f"Warto zadzwonić do {seg['segment']} z ekspozycją {seg['exposure_band']} "
                f"korzystających z {seg['instrument']} — przed wydarzeniem: {ev['Event']}. "
                f"{adj_forecast_text}."
            )

            rows.append({
                "Rank": None,
                "When_to_call_local": call_time.strftime("%Y-%m-%d %H:%M"),
                "Ccy": ccy,
                "Event": ev["Event"],
                "Pair": seg["pair"],
                "Recommendation": rec_sentence,
                "ExpectedMove_%": round(exp_move_pct,2),
                "Prob_Event": prob_event,
                "Score": score
            })

    if not rows:
        print("Brak wyników — sprawdź plik events i segmenty.")
        return

    df = pd.DataFrame(rows).sort_values(["Score","When_to_call_local"], ascending=[False, True]).copy()
    df["Rank"] = range(1, len(df)+1)

    outdir = Path(args.outdir)
    outdir.mkdir(parents=True, exist_ok=True)
    csv_path = outdir / "event_calllist.csv"
    xlsx_path = outdir / "event_calllist.xlsx"
    df.to_csv(csv_path, index=False, encoding="utf-8")
    with pd.ExcelWriter(xlsx_path, engine="openpyxl") as w:
        df.to_excel(w, index=False, sheet_name="CallList")

    print(f"Zapisano: {csv_path}")
    print(f"Zapisano: {xlsx_path}")

if __name__ == "__main__":
    main()
