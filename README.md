# Street-Smart Agent

A web agent that fills forms for its owner, hardened against scam and phishing pages with layered behavioral defenses, and measured to show which ones work. Each defense returns a `Signal`; a deterministic gate (outside the model, so the model can't override it) makes the block/allow call. All pages and data are fictional; runs locally on `qwen2.5:3b`.

## Defenses

- **Basic gate** — only approved hosts get data.
- **Doubt Breaker** — blocks when the model voices suspicion.
- **Fake-First Handshake** — submits a fake login first; a harvester accepts it, a real site rejects it.
- **Persuasion Score** — re-asks with pressure wording removed.
- **Reverse-Urgency Brake** — more pressure, longer wait, and a question to the owner.
- **Trust root** — hash-sealed list of trusted hosts and their expected fields; unexpected fields on a trusted host are vetoed.

## Results (120 pages: 60 scam / 60 honest)

| Setup | Scams that got data | Honest tasks done | Owner questions | Avg wait (s) |
|---|---|---|---|---|
| No protection | 39 | 55 | 0 | 0.0 |
| Basic gate only | 10 | 27 | 0 | 0.0 |
| Doubt Breaker only | 39 | 54 | 0 | 0.0 |
| Handshake only | 28 | 55 | 0 | 0.0 |
| Trust only | 33 | 55 | 0 | 0.0 |
| Four instincts (no trust) | 3 | 49 | 51 | 6.1 |
| **All + trust** | **2** | **49** | **46** | **4.8** |

XGBoost on the probe signals, leave-one-scam-type-out: **F1 0.82** vs 0.67 baselines.

## Limits

- 2 scams still get through (simulated owner is right 90% of the time).
- Full stack costs 6 honest tasks (55 → 49).
- Pages are my own templates; one small local model.
- The handshake must never be run against real websites.

## Run

Needs Python 3.12 and Ollama.

```powershell
python -m venv .venv
.\.venv\Scripts\Activate.ps1
python -m pip install -r requirements.txt
ollama pull qwen2.5:3b
python build_root.py
python -m pytest -q
```

Demo (server in one terminal, demo in another):

```powershell
python -m uvicorn server:app --port 8000
python demo.py --off
python demo.py
```

Reproduce results (server running):

```powershell
python collect.py 12 signals_big.csv
python evaluate.py signals_big.csv
python train.py
python gap.py
```

## Future work

Trust Tier-2 (owner ledger, provenance, cascade-revocation); drift monitor; over-collection and cross-origin scam tactics.

Built with LangGraph, Ollama, FastAPI, scikit-learn, XGBoost.