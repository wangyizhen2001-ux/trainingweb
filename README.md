# Solutions Architect Capability Counter

Compute capability frequencies from a scraped Excel table to identify key capabilities for the Solutions Architect role.

## Input format
- Excel file with at least these columns (case-insensitive): `Title`, `Responsibilities`, `Qualifications`, `Link`.
- Only `Responsibilities` and `Qualifications` are analyzed.

## Install
```bash
pip install -r requirements.txt
```

## Run
```bash
python sa_capability_counter.py --input /path/to/input.xlsx --output /path/to/output.xlsx
```

Options:
- `--per-row-unique`: Count each capability at most once per row (posting). Default counts are per-line unique.
- `--no-per-line-unique`: Disable per-line unique counting.

## Output
An Excel file with sheets:
- `dimension_summary`: Total counts per dimension (Technology Abilities, Business Abilities, Influence)
- `item_summary`: Counts per capability item with example matched lines
- `taxonomy`: Capability taxonomy and patterns used
- `detail`: Per-row matches with items found

## Notes
- Counting is case-insensitive. Each item is counted at most once per line by default (e.g., repeated mentions within a bullet count once).
- You can extend the taxonomy in `sa_capability_counter.py` inside `build_taxonomy()`.