#!/usr/bin/env python3

import argparse
import re
import sys
from dataclasses import dataclass
from typing import Dict, List, Pattern, Tuple, Iterable, Set, Any, Optional

from openpyxl import load_workbook, Workbook


@dataclass
class CapabilityItem:
    dimension: str
    item: str
    patterns: List[str]


def build_taxonomy() -> List[CapabilityItem]:
    technology: List[CapabilityItem] = [
        CapabilityItem(
            "Technology Abilities",
            "Cloud Platforms",
            [
                r"aws|amazon\s+web\s+services",
                r"azure|microsoft\s+azure",
                r"gcp|google\s+cloud",
                r"cloud\s+platforms?",
                r"cloud\s+provider(s)?",
            ],
        ),
        CapabilityItem(
            "Technology Abilities",
            "Architecture & Design",
            [
                r"solution\s+architecture",
                r"reference\s+architecture",
                r"design\s+patterns?",
                r"microservices?",
                r"event[-\s]?driven",
                r"soa|service[-\s]?oriented",
                r"rest(ful)?|graphql|soap",
                r"scalab(le|ility)|resilien(t|ce)|high\s+availability|performance\s+(tuning|engineering|requirements)|capacity\s+planning|sizing",
            ],
        ),
        CapabilityItem(
            "Technology Abilities",
            "Containers & Orchestration",
            [
                r"kubernetes|k8s",
                r"docker|containers?",
                r"helm",
            ],
        ),
        CapabilityItem(
            "Technology Abilities",
            "Infrastructure as Code",
            [
                r"terraform|pulumi|cloudformation|ansible",
            ],
        ),
        CapabilityItem(
            "Technology Abilities",
            "CI/CD & DevOps",
            [
                r"ci\s*/\s*cd|continuous\s+integration|continuous\s+delivery",
                r"jenkins|gitlab\s+ci|github\s+actions|azure\s+devops",
                r"devops",
            ],
        ),
        CapabilityItem(
            "Technology Abilities",
            "APIs & Integration",
            [
                r"api\s+gateway|api(s)?",
                r"rest(ful)?|graphql|soap",
                r"message\s+queue|messaging|kafka|rabbitmq|sns|sqs",
                r"event[-\s]?driven",
            ],
        ),
        CapabilityItem(
            "Technology Abilities",
            "Databases & Data",
            [
                r"sql|postgres(sql)?|my\s?sql|oracle|sql\s+server",
                r"nosql|dynamo(db)?|mongo(db)?|cassandra|redis",
                r"data\s+model(ing|s)|etl|data\s+pipeline(s)?",
            ],
        ),
        CapabilityItem(
            "Technology Abilities",
            "Networking & Infra",
            [
                r"vpc|subnet(s)?|cidr",
                r"dns|load\s+balancer|alb|nlb|cloudfront|waf",
                r"vpn|direct\s+connect|route\s*53",
            ],
        ),
        CapabilityItem(
            "Technology Abilities",
            "Security & Compliance",
            [
                r"iam|identity\s+and\s+access",
                r"oauth|oidc|saml",
                r"tls|ssl|encryption|kms",
                r"security\s+best\s+practices|security\s+architecture",
                r"hipaa|pci|soc\s*2|gdpr|compliance",
            ],
        ),
        CapabilityItem(
            "Technology Abilities",
            "Observability & Reliability",
            [
                r"monitor(ing)?|logging|tracing",
                r"prometheus|grafana|cloudwatch|datadog|new\s+relic|splunk",
                r"sla(s)?|slo(s)?|high\s+availability|disaster\s+recovery|dr",
            ],
        ),
        CapabilityItem(
            "Technology Abilities",
            "Programming & Scripting",
            [
                r"python|java|node\.?js|typescript|javascript|golang|go\s+language|c#|\.net|bash|shell",
            ],
        ),
        CapabilityItem(
            "Technology Abilities",
            "Cost Optimization",
            [
                r"cost\s+optimi[sz]ation|finops|tco|cost\s+(control|management)",
            ],
        ),
    ]

    business: List[CapabilityItem] = [
        CapabilityItem(
            "Business Abilities",
            "Requirements & Discovery",
            [
                r"requirements?\s+(gathering|elicitation)|discovery",
                r"workshop(s)?|user\s+stories|use\s+cases|interview(s)?",
            ],
        ),
        CapabilityItem(
            "Business Abilities",
            "Scoping & Estimation",
            [
                r"scop(e|ing)|sizing|estimati(on|e)|tco|roi|business\s+case",
            ],
        ),
        CapabilityItem(
            "Business Abilities",
            "Proposal & RFP",
            [
                r"proposal(s)?|rfp(s)?|rfi(s)?|sow|statement\s+of\s+work|bid(s)?|tender(s)?",
            ],
        ),
        CapabilityItem(
            "Business Abilities",
            "Value Articulation",
            [
                r"value\s+proposition|business\s+value|outcomes?|benefit(s)?|impact",
            ],
        ),
        CapabilityItem(
            "Business Abilities",
            "Vendor & Partner Management",
            [
                r"vendor(s)?|partner(s)?|alliances?|ecosystem|procurement",
            ],
        ),
        CapabilityItem(
            "Business Abilities",
            "Compliance & Risk Management",
            [
                r"governance|risk(s)?|compliance|audit(s)?|policy|controls",
            ],
        ),
        CapabilityItem(
            "Business Abilities",
            "Industry & Domain Knowledge",
            [
                r"industry|domain\s+knowledge|vertical(s)?",
            ],
        ),
    ]

    influence: List[CapabilityItem] = [
        CapabilityItem(
            "Influence",
            "Stakeholder Management",
            [
                r"stakeholder(s)?|executive(s)?|c[-\s]?suite|c[-\s]?level|vp(s)?|director(s)?|alignment",
            ],
        ),
        CapabilityItem(
            "Influence",
            "Communication & Presentation",
            [
                r"presentation(s)?|present|storytelling|whiteboard(ing)?",
                r"communication(s)?|written\s+communication|writing|documentation",
                r"demo(s)?|demonstration(s)?",
            ],
        ),
        CapabilityItem(
            "Influence",
            "Leadership & Mentoring",
            [
                r"lead(ership)?|mentor(ing)?|coach(ing)?|guid(e|ance)",
            ],
        ),
        CapabilityItem(
            "Influence",
            "Collaboration & Facilitation",
            [
                r"collaborat(e|ion)|cross[-\s]?functional|facilitat(e|ion)|workshop(s)?|teamwork",
            ],
        ),
        CapabilityItem(
            "Influence",
            "Negotiation & Objection Handling",
            [
                r"negotiat(e|ion)|objection(s)?|influenc(e|ing)|persua(sion|de)",
            ],
        ),
        CapabilityItem(
            "Influence",
            "Customer Relationship",
            [
                r"customer(s)?|client(s)?|account(s)?|relationship(s)?|stakeholder\s+management",
            ],
        ),
        CapabilityItem(
            "Influence",
            "Change Management & Enablement",
            [
                r"adoption|enablement|change\s+management|training|evangelis(m|e)",
            ],
        ),
    ]

    return technology + business + influence


def compile_item_regex(patterns: List[str]) -> Pattern:
    parts = [f"(?:{p})" for p in patterns]
    return re.compile("|".join(parts), flags=re.IGNORECASE)


def normalize_text(value: Any) -> str:
    if value is None:
        return ""
    text = str(value)
    text = text.replace("\u2022", "•").replace("\u2013", "–").replace("\u2014", "—")
    return text


def split_into_lines(text: str) -> List[str]:
    if not text:
        return []
    parts = re.split(r"[\n\r]+|\s*[•\-–—·●]\s+|;\s+", text)
    return [p.strip() for p in parts if p and p.strip()]


def read_excel_rows(input_path: str) -> Tuple[List[Dict[str, Any]], List[str]]:
    wb = load_workbook(filename=input_path, data_only=True, read_only=True)
    ws = wb.active
    rows_iter = ws.iter_rows(values_only=True)
    try:
        headers = next(rows_iter)
    except StopIteration:
        wb.close()
        raise ValueError("Input Excel has no rows")
    headers_list: List[str] = [str(h) if h is not None else "" for h in headers]
    data_rows: List[Dict[str, Any]] = []
    for r in rows_iter:
        row_dict = {headers_list[i]: r[i] if i < len(r) else None for i in range(len(headers_list))}
        data_rows.append(row_dict)
    wb.close()
    return data_rows, headers_list


def find_columns(headers: List[str]) -> Tuple[str, Optional[str], Optional[str], Optional[str]]:
    target_map: Dict[str, Optional[str]] = {
        "title": None,
        "responsibilities": None,
        "qualifications": None,
        "link": None,
    }
    for col in headers:
        key = re.sub(r"[^a-z]", "", (col or "").lower())
        if key == "title":
            target_map["title"] = col
        elif key.startswith("responsibilit"):
            target_map["responsibilities"] = col
        elif key.startswith("qualification") or key.startswith("requirement"):
            target_map["qualifications"] = col
        elif key in ("link", "url", "joblink"):
            target_map["link"] = col
    missing = [k for k, v in target_map.items() if v is None and k in ("responsibilities", "qualifications")]
    if missing:
        raise ValueError(f"Missing required column(s): {', '.join(missing)}")
    # Title and link optional; pick first/last fallback if absent
    title_col = target_map["title"] or (headers[0] if headers else None)
    link_col = target_map["link"] or (headers[3] if len(headers) >= 4 else (headers[-1] if headers else None))
    return title_col or "", target_map["responsibilities"], target_map["qualifications"], link_col or ""


def count_capabilities(
    rows: List[Dict[str, Any]],
    title_col: str,
    resp_col: str,
    qual_col: str,
    link_col: str,
    per_line_unique: bool = True,
    per_row_unique: bool = False,
) -> Tuple[List[Dict[str, Any]], List[Dict[str, Any]], List[Dict[str, Any]]]:
    taxonomy = build_taxonomy()
    compiled: Dict[Tuple[str, str], Pattern] = {
        (cap.dimension, cap.item): compile_item_regex(cap.patterns) for cap in taxonomy
    }

    item_to_count: Dict[Tuple[str, str], int] = {k: 0 for k in compiled.keys()}
    item_to_examples: Dict[Tuple[str, str], Set[str]] = {k: set() for k in compiled.keys()}

    detail_rows: List[Dict[str, Any]] = []

    for idx, row in enumerate(rows):
        title = normalize_text(row.get(title_col))
        link = normalize_text(row.get(link_col))
        responsibilities = normalize_text(row.get(resp_col))
        qualifications = normalize_text(row.get(qual_col))

        combined_lines: List[str] = split_into_lines(responsibilities) + split_into_lines(qualifications)
        row_item_hits: Dict[Tuple[str, str], int] = {k: 0 for k in compiled.keys()}

        for line in combined_lines:
            if not line:
                continue
            line_lower = line.lower()
            for key, regex in compiled.items():
                if regex.search(line_lower):
                    if per_row_unique and row_item_hits[key] > 0:
                        continue
                    if per_line_unique:
                        row_item_hits[key] += 1
                    else:
                        row_item_hits[key] += len(regex.findall(line_lower))
                    if len(item_to_examples[key]) < 5:
                        example = line.strip()
                        if len(example) > 200:
                            example = example[:197] + "..."
                        item_to_examples[key].add(example)

        for key, c in row_item_hits.items():
            item_to_count[key] += c

        matched_items = [f"{dim} :: {item}" for (dim, item), c in row_item_hits.items() if c > 0]
        detail_rows.append(
            {
                "RowIndex": idx,
                "Title": title,
                "Link": link,
                "MatchedItems": "; ".join(sorted(matched_items)),
                "NumMatchedItems": len([1 for c in row_item_hits.values() if c > 0]),
                "TotalLineHits": sum(row_item_hits.values()),
            }
        )

    item_records: List[Dict[str, Any]] = []
    for (dim, item), count in item_to_count.items():
        examples = list(item_to_examples[(dim, item)])
        item_records.append(
            {
                "Dimension": dim,
                "Item": item,
                "Count": int(count),
                "Examples": " | ".join(examples),
            }
        )
    item_records.sort(key=lambda r: (r["Dimension"], -r["Count"]))

    # Dimension totals
    dim_totals: Dict[str, int] = {}
    for rec in item_records:
        dim_totals[rec["Dimension"]] = dim_totals.get(rec["Dimension"], 0) + rec["Count"]
    dim_records = [{"Dimension": d, "Count": c} for d, c in dim_totals.items()]
    dim_records.sort(key=lambda r: -r["Count"])

    return item_records, dim_records, detail_rows


def taxonomy_rows() -> List[Dict[str, Any]]:
    rows: List[Dict[str, Any]] = []
    for cap in build_taxonomy():
        rows.append(
            {
                "Dimension": cap.dimension,
                "Item": cap.item,
                "Patterns": ", ".join(cap.patterns),
            }
        )
    rows.sort(key=lambda r: (r["Dimension"], r["Item"]))
    return rows


def write_output_excel(
    output_path: str,
    dim_records: List[Dict[str, Any]],
    item_records: List[Dict[str, Any]],
    taxonomy_records: List[Dict[str, Any]],
    detail_records: List[Dict[str, Any]],
) -> None:
    wb = Workbook()
    # Remove default sheet
    default_sheet = wb.active
    wb.remove(default_sheet)

    def write_sheet(name: str, records: List[Dict[str, Any]]):
        ws = wb.create_sheet(title=name)
        if not records:
            return
        headers = list(records[0].keys())
        ws.append(headers)
        for rec in records:
            ws.append([rec.get(h, "") for h in headers])

    write_sheet("dimension_summary", dim_records)
    write_sheet("item_summary", item_records)
    write_sheet("taxonomy", taxonomy_records)
    write_sheet("detail", detail_records)

    wb.save(output_path)


def run(input_path: str, output_path: str, per_row_unique: bool, per_line_unique: bool) -> None:
    rows, headers = read_excel_rows(input_path)
    title_col, resp_col, qual_col, link_col = find_columns(headers)
    item_records, dim_records, detail_records = count_capabilities(
        rows=rows,
        title_col=title_col,
        resp_col=resp_col or "",
        qual_col=qual_col or "",
        link_col=link_col or "",
        per_line_unique=per_line_unique,
        per_row_unique=per_row_unique,
    )
    write_output_excel(
        output_path=output_path,
        dim_records=dim_records,
        item_records=item_records,
        taxonomy_records=taxonomy_rows(),
        detail_records=detail_records,
    )


def parse_args(argv: Iterable[str]) -> argparse.Namespace:
    parser = argparse.ArgumentParser(
        description=(
            "Compute capability frequencies for Solutions Architect from an Excel file. "
            "Input must include columns for Responsibilities and Qualifications."
        )
    )
    parser.add_argument(
        "--input",
        dest="input_path",
        required=True,
        help="Path to input Excel file (e.g., scraped job table)",
    )
    parser.add_argument(
        "--output",
        dest="output_path",
        required=True,
        help="Path to output Excel file",
    )
    parser.add_argument(
        "--per-row-unique",
        dest="per_row_unique",
        action="store_true",
        help=(
            "Count each item at most once per row (job posting). Default is False, counting per-line unique occurrences."
        ),
    )
    parser.add_argument(
        "--no-per-line-unique",
        dest="no_per_line_unique",
        action="store_true",
        help=(
            "Disable per-line unique counting. By default, each item counts at most once per line."
        ),
    )
    return parser.parse_args(list(argv))


def main(argv: Iterable[str]) -> None:
    args = parse_args(argv)
    per_line_unique = not args.no_per_line_unique
    run(
        input_path=args.input_path,
        output_path=args.output_path,
        per_row_unique=args.per_row_unique,
        per_line_unique=per_line_unique,
    )


if __name__ == "__main__":
    main(sys.argv[1:])