# Solutions Architect Capability Frequency (Excel -> Excel)

This script reads an Excel file containing Solutions Architect job postings and produces an Excel summary of capability frequencies across three dimensions: Technology Abilities, Business Abilities, and Influence.

Input is expected to contain job postings with 4 fields: `Title`, `Responsibilities`, `Qualifications`, `Link`. The script reads only `Responsibilities` and `Qualifications` to count capability occurrences.

It supports two input layouts:
- Columns named `Title`, `Responsibilities`, `Qualifications`, `Link` (case-insensitive)
- Transposed layout where the first column contains these labels and each subsequent column is a posting

Counts are based on individual lines within Responsibilities/Qualifications. Each capability item is counted at most once per line, even if multiple synonyms are present.

## Setup

```bash
python -m pip install -r requirements.txt
```

## Run

```bash
python sa_capability_frequency.py --input /absolute/path/to/input.xlsx --output /absolute/path/to/output.xlsx
```

Optional sheet name:

```bash
python sa_capability_frequency.py --input /path/input.xlsx --output /path/output.xlsx --sheet Sheet1
```

Output workbook contains:
- `Summary`: rows of `Dimension`, `Item`, `Count`
- `Taxonomy`: the classification and regex patterns used for matching

## Notes
- The taxonomy is tailored for Solutions Architect roles and can be expanded by editing `build_taxonomy()` in `sa_capability_frequency.py`.
- Responsibilities/Qualifications are split into lines; bullets and numbered lists are handled. Items are deduplicated per line.