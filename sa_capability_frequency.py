#!/usr/bin/env python3
import argparse
import sys
import re
from collections import defaultdict
from typing import Dict, List, Tuple, Iterable

import pandas as pd


CapabilityCounts = Dict[Tuple[str, str], int]


def build_taxonomy() -> Dict[str, Dict[str, List[str]]]:
    """Return taxonomy for Solutions Architect grouped by 3 dimensions with keyword patterns.

    Each item is a list of keyword/phrase patterns (regex strings) to detect in a line.
    Matching is case-insensitive and uses word boundaries where sensible.
    """
    return {
        "Technology Abilities": {
            "Cloud Platforms": [
                r"\baws\b", r"amazon web services", r"\bazure\b", r"microsoft azure",
                r"\bgcp\b", r"google cloud", r"google cloud platform"
            ],
            "Architecture & Design": [
                r"architecture", r"architectural", r"design pattern", r"solution design",
                r"reference architecture", r"system design", r"enterprise architecture",
                r"microservices?", r"event-?driven", r"soa"
            ],
            "APIs & Integration": [
                r"\bapi\b", r"restful", r"rest api", r"graphql", r"integration",
                r"web services", r"soap", r"sdk"
            ],
            "Containers & Orchestration": [
                r"docker", r"kubernetes", r"\bk8s\b", r"eks", r"aks", r"gke",
                r"containeri[sz]ation"
            ],
            "IaC & DevOps": [
                r"terraform", r"cloudformation", r"ansible", r"pulumi",
                r"ci/cd", r"continuous integration", r"continuous delivery", r"devops",
                r"pipelines?"
            ],
            "Security": [
                r"security", r"iam", r"encryption", r"key management", r"kms",
                r"vulnerability", r"compliance", r"hipaa", r"pci", r"soc\s*2", r"iso\s*27001",
                r"zero trust"
            ],
            "Networking": [
                r"vpc", r"subnet", r"routing", r"dns", r"load balancer", r"nginx",
                r"firewall", r"vpn", r"network(ing)?"
            ],
            "Data & Analytics": [
                r"data (lake|warehouse)", r"etl", r"elt", r"streaming", r"kafka", r"spark",
                r"snowflake", r"bigquery", r"redshift", r"lakehouse", r"analytics"
            ],
            "Databases": [
                r"sql", r"nosql", r"postgresql?", r"mysql", r"oracle", r"mariadb",
                r"mongodb", r"dynamodb", r"cassandra", r"neo4j"
            ],
            "Programming": [
                r"python", r"java", r"javascript", r"node\.js", r"nodejs", r"typescript",
                r"go(lang)?", r"c#", r"\.net"
            ],
            "Performance & Reliability": [
                r"scalab(le|ility)", r"high availability", r"resilien(t|ce)", r"disaster recovery",
                r"performance", r"latency", r"capacity planning"
            ],
            "Observability": [
                r"monitoring", r"logging", r"tracing", r"prometheus", r"grafana",
                r"elk", r"elasticsearch", r"datadog", r"new relic", r"splunk"
            ],
        },
        "Business Abilities": {
            "Requirements & Discovery": [
                r"requirements?", r"discovery", r"elicitation", r"user stories?",
                r"acceptance criteria", r"use cases?", r"workshops?"
            ],
            "Scoping & Solutioning": [
                r"scop(e|ing)", r"solution(ing)?", r"fit-?gap", r"roadmap",
                r"architecture review", r"technical assessment"
            ],
            "ROI / TCO & Business Case": [
                r"roi", r"tco", r"total cost of ownership", r"business case",
                r"value (realization|proposition)", r"benefits? reali[sz]ation"
            ],
            "Pricing & Estimation": [
                r"pricing", r"estimate|estimation", r"level of effort", r"lo[eE]",
                r"quot(e|ation)", r"bill of materials|bom"
            ],
            "RFP/RFI & Proposals": [
                r"rfp", r"rfi", r"rfq", r"proposals?", r"sow", r"statement of work",
                r"tender", r"bid"
            ],
            "Industry / Domain Knowledge": [
                r"industry", r"domain", r"vertical", r"healthcare", r"financial",
                r"telecom", r"retail", r"manufactur(ing)?", r"public sector"
            ],
            "Business Process & Mapping": [
                r"business process", r"process mapping", r"bpmn", r"operating model",
                r"journey mapping", r"as-is", r"to-be"
            ],
            "Sales / Pre-Sales Collaboration": [
                r"pre-?sales", r"sales", r"account(\s+executive|s?)", r"solution partner",
                r"partner ecosystem", r"go-?to-?market", r"gtm"
            ],
            "Cost Optimization / FinOps": [
                r"cost optimiz(e|ation)", r"finops", r"rightsizing", r"reserved instances?",
                r"savings plans?", r"cost control", r"capacity optimiz(e|ation)"
            ],
            "Compliance & Risk": [
                r"compliance", r"risk", r"governance", r"audit", r"regulator(y|ion)"
            ],
        },
        "Influence": {
            "Communication & Presentation": [
                r"communication", r"present(ation|ing)?", r"storytelling", r"demo(s)?",
                r"whiteboarding"
            ],
            "Executive Engagement": [
                r"executive", r"c-?suite", r"cxo", r"vp", r"board", r"stakeholder(s)?",
                r"exec(utive)? briefing"
            ],
            "Workshops & Facilitation": [
                r"workshop(s)?", r"facilitat(e|ion|or)", r"design thinking", r"discovery session"
            ],
            "Mentoring & Coaching": [
                r"mentor(ing)?", r"coach(ing)?", r"enablement", r"training"
            ],
            "Cross-functional Leadership": [
                r"cross-?functional", r"leadership", r"matrix(ed)? team", r"influence without authority"
            ],
            "Negotiation": [
                r"negotiat(e|ion)", r"trade-?off(s)?", r"conflict resolution"
            ],
            "Change Management & Buy-in": [
                r"change management", r"buy-?in", r"adoption", r"stakeholder alignment"
            ],
            "Customer Advocacy": [
                r"customer advocate|advocacy", r"voice of the customer", r"customer success"
            ],
            "Thought Leadership": [
                r"thought leadership", r"blog", r"whitepaper", r"conference", r"speaker|speaking"
            ],
        },
    }


def compile_taxonomy_patterns(taxonomy: Dict[str, Dict[str, List[str]]]):
    compiled = {}
    for dimension, items in taxonomy.items():
        compiled[dimension] = {}
        for item, patterns in items.items():
            compiled[dimension][item] = [re.compile(pat, flags=re.IGNORECASE) for pat in patterns]
    return compiled


def split_into_lines(text: str) -> List[str]:
    if text is None:
        return []
    s = str(text).replace("\r", "\n")
    # Normalize common bullet characters to newlines
    s = re.sub(r"[•●▪︎·\u2022\u2023\u25E6\u2043]", "\n", s)
    # Split on newlines
    raw_lines = s.split("\n")
    normalized: List[str] = []
    for raw in raw_lines:
        line = raw.strip()
        if not line:
            continue
        # Remove leading bullets/numbers/dashes
        line = re.sub(r"^(?:[-–—*]\s+|\d+\.|\([0-9a-zA-Z]\))\s*", "", line)
        # Collapse inner whitespace
        line = re.sub(r"\s+", " ", line).strip()
        if line:
            normalized.append(line)
    return normalized


def find_items_in_line(line: str, compiled_taxonomy) -> Iterable[Tuple[str, str]]:
    found: List[Tuple[str, str]] = []
    for dimension, items in compiled_taxonomy.items():
        for item_name, regex_list in items.items():
            if any(rgx.search(line) for rgx in regex_list):
                found.append((dimension, item_name))
    return found


def normalize_dataframe(df: pd.DataFrame) -> pd.DataFrame:
    """Normalize dataframe to have columns: Title, Responsibilities, Qualifications, Link.

    Supports two layouts:
    - Columnar: columns already include those names (case-insensitive)
    - Transposed: first column contains labels Title/Responsibilities/Qualifications/Link and each column is a posting
    """
    target_cols = ["Title", "Responsibilities", "Qualifications", "Link"]

    def find_col(df_cols, name):
        for c in df_cols:
            if str(c).strip().lower() == name.lower():
                return c
        return None

    # Case 1: columnar
    if all(find_col(df.columns, c) is not None for c in target_cols):
        col_map = {find_col(df.columns, c): c for c in target_cols}
        normalized = df.rename(columns=col_map)[target_cols].copy()
        return normalized

    # Case 2: transposed with first column as labels
    first_col = df.columns[0]
    labels = df[first_col].astype(str).str.strip().str.lower().tolist()
    needed = {c.lower() for c in target_cols}
    if set(labels) >= needed:
        pivot = df.set_index(first_col)
        pivot.index = pivot.index.str.strip()
        # Select rows matching target labels (case-insensitive) and transpose
        selector = {lbl: lbl.lower() in needed for lbl in pivot.index.str.lower()}
        subset = pivot.loc[[lbl for lbl, keep in selector.items() if keep]]
        transposed = subset.T
        # Normalize column names to Title/Responsibilities/Qualifications/Link
        rename_map = {}
        for col in transposed.columns:
            key = col.strip().lower()
            if key == "title":
                rename_map[col] = "Title"
            elif key == "responsibilities":
                rename_map[col] = "Responsibilities"
            elif key == "qualifications":
                rename_map[col] = "Qualifications"
            elif key == "link":
                rename_map[col] = "Link"
        transposed = transposed.rename(columns=rename_map)
        # Ensure all columns present
        for c in target_cols:
            if c not in transposed.columns:
                transposed[c] = None
        return transposed[target_cols].copy()

    raise ValueError(
        "Input Excel must have either columns Title/Responsibilities/Qualifications/Link, "
        "or have these labels in the first column with postings in subsequent columns."
    )


def aggregate_counts(df: pd.DataFrame, compiled_taxonomy) -> CapabilityCounts:
    counts: CapabilityCounts = defaultdict(int)

    for _, row in df.iterrows():
        # Extract lines from Responsibilities and Qualifications
        lines: List[str] = []
        for field in ("Responsibilities", "Qualifications"):
            values = row.get(field)
            if pd.isna(values):
                continue
            lines.extend(split_into_lines(str(values)))

        # For each line, count each item at most once
        for line in lines:
            found_items = find_items_in_line(line, compiled_taxonomy)
            # Deduplicate items within this line
            for dim, item in set(found_items):
                counts[(dim, item)] += 1

    return counts


def counts_to_dataframe(counts: CapabilityCounts) -> pd.DataFrame:
    records = [
        {"Dimension": dim, "Item": item, "Count": cnt}
        for (dim, item), cnt in counts.items()
    ]
    if not records:
        return pd.DataFrame(columns=["Dimension", "Item", "Count"])
    df = pd.DataFrame(records)
    # Sort by Dimension then Count desc then Item
    df = df.sort_values(by=["Dimension", "Count", "Item"], ascending=[True, False, True])
    return df


def write_output_excel(summary_df: pd.DataFrame, taxonomy: Dict[str, Dict[str, List[str]]], output_path: str):
    with pd.ExcelWriter(output_path, engine="xlsxwriter") as writer:
        summary_df.to_excel(writer, sheet_name="Summary", index=False)

        # Write taxonomy for transparency
        taxonomy_rows = []
        for dim, items in taxonomy.items():
            for item, patterns in items.items():
                taxonomy_rows.append({
                    "Dimension": dim,
                    "Item": item,
                    "Patterns": "; ".join(patterns)
                })
        pd.DataFrame(taxonomy_rows).sort_values(["Dimension", "Item"]).to_excel(
            writer, sheet_name="Taxonomy", index=False
        )

        # Auto-adjust column widths for Summary
        for sheet_name in ("Summary", "Taxonomy"):
            worksheet = writer.sheets[sheet_name]
            df_ref = summary_df if sheet_name == "Summary" else pd.DataFrame(taxonomy_rows)
            for i, col in enumerate(df_ref.columns):
                max_len = max([len(str(x)) for x in [col] + df_ref[col].astype(str).tolist()] + [10])
                worksheet.set_column(i, i, min(max_len + 2, 60))


def read_input_excel(input_path: str, sheet: str | None = None) -> pd.DataFrame:
    df = pd.read_excel(input_path, sheet_name=sheet)
    if isinstance(df, dict):
        # If a dict of sheets returned, prefer the first sheet
        first_df = next(iter(df.values()))
        return first_df
    return df


def main(argv: List[str]) -> int:
    parser = argparse.ArgumentParser(
        description=(
            "Compute capability frequencies for Solutions Architect role from an Excel table. "
            "Counts are based on lines in Responsibilities and Qualifications; each item is counted at most once per line."
        )
    )
    parser.add_argument("--input", required=True, help="Path to input Excel file (.xlsx)")
    parser.add_argument("--output", required=True, help="Path to output Excel file (.xlsx)")
    parser.add_argument("--sheet", default=None, help="Optional sheet name to read from input")
    args = parser.parse_args(argv)

    # Load input
    raw_df = read_input_excel(args.input, sheet=args.sheet)
    df = normalize_dataframe(raw_df)

    # Build taxonomy and compile regexes
    taxonomy = build_taxonomy()
    compiled_taxonomy = compile_taxonomy_patterns(taxonomy)

    # Aggregate counts
    counts = aggregate_counts(df, compiled_taxonomy)
    summary_df = counts_to_dataframe(counts)

    # Write output
    write_output_excel(summary_df, taxonomy, args.output)

    print(f"Processed {len(df)} postings. Wrote summary to: {args.output}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main(sys.argv[1:]))