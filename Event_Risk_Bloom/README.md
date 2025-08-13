
# Event-Risk Call-List — Prototyp (Python, segmentowy, bez klientów)

**Cel:** automatyczny output w stylu:
> „Warto zadzwonić do eksporterów EUR z ekspozycją 20–50 mln korzystających z instrumentu X...”

## Co potrafi (v0)
- Ładuje **kalendarz wydarzeń** (`data/events_sample.csv` lub własny CSV).
- Dla każdego wydarzenia estymuje **Expected Move** (na razie heurystyka: High/Medium/Low).
- Szacuje **bias wobec konsensusu** na podstawie `data/events_history_sample.csv` (medianowa niespodzianka vs konsensus).
- Generuje **anonimowe rekomendacje segmentowe** (bez danych klientowskich).
- Zapisuje wynik do CSV i XLSX w `output/`.

## TODO / miejsca na rozbudowę
- [ ] **Spot cone / probabilistyczna dystrybucja ruchu** — funkcja stub w `src/expmove.py`.
- [ ] Podpięcie **LSEG Workspace / RDP** do automatycznego pobierania historii FX i kalendarza.
- [ ] Wariant **PDF** (np. weasyprint / reportlab) z 2-stronicowym „Event Risk Radar”.
- [ ] Dashboard (np. Streamlit) z suwakami wag i live-refresh.

## Struktura
```
event_risk_project/
  ├─ config/
  │   ├─ segments.json
  │   └─ config.json
  ├─ data/
  │   ├─ events_sample.csv
  │   └─ events_history_sample.csv
  ├─ output/               # wyniki .csv i .xlsx
  ├─ src/
  │   ├─ __init__.py
  │   ├─ io_utils.py
  │   ├─ bias.py
  │   ├─ expmove.py
  │   ├─ scoring.py
  │   └─ event_risk_calllist.py
  ├─ main.py               # uruchomienie
  └─ requirements.txt
```

## Uruchomienie (lokalne)
```bash
pip install -r requirements.txt
python main.py
# lub
python -m src.event_risk_calllist --events data/events_sample.csv --history data/events_history_sample.csv
```

## Format wejścia (events.csv)
Kolumny: `Date, Time, Ccy, Event, Importance, Consensus, Prior, Prob_Event`
- `Consensus` i `Prior` mogą być procentami (np. `3.2%`), dla stóp może być tekst (wtedy bias się nie wyliczy).
- `Prob_Event` dla posiedzeń BC (jeśli brak — traktowane jako 1.0).

## Jak działa bias (skrót)
- Dla (Ccy, Event) szukamy w `events_history_sample.csv` wpisów z **Consensus** i **Actual** (procentowe).
- Liczymy medianę **surprise** = (Actual - Consensus) / |Consensus|.
- Ograniczamy wynik do ±3 p.p. (konfigurowalne) i wstawiamy jako korektę konsensusu w tekście rekomendacji.
