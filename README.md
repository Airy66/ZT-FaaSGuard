# ZT-FaaSGuard Experiment Pipeline

This repository provides a reproducible **simulation + synthetic prototype measurement** pipeline
for the ZT-FaaSGuard manuscript figures/tables.

## Quick start

```bash
python3 -m venv .venv
source .venv/bin/activate
pip install -r requirements.txt
python experiments/run_all.py
```

Outputs are written to `outputs/`:
- `figures/Fig5` ... `Fig12`
- `tables/Table4.csv`, `Table5.csv`, `Table6.csv`
- `data/*.csv`
