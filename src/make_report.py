"""Create a review report from CSV facts using only the standard library.

Usage: python -m src.make_report
"""
from __future__ import annotations

import json
from pathlib import Path
from src.controls import build_summary, ROOT


def main() -> None:
    report = build_summary()
    out = ROOT / "reports"
    out.mkdir(exist_ok=True)
    (out / "validation_summary.json").write_text(json.dumps(report, indent=2, ensure_ascii=False) + "\n", encoding="utf-8")
    lines = [
        "# November 2026 | Fund Accounting Control Pack",
        "",
        "**Review date:** 30 November 2026  \n**Currency:** PLN",
        "",
        "## Fund snapshot (PLN)",
        "",
        "| Fund | Portfolio assets | Book cash | Fee accrual | Draft NAV | NAV/unit | Open exceptions | Decision |",
        "|---|---:|---:|---:|---:|---:|---:|---|",
    ]
    for fid, f in report["funds"].items():
        lines.append(f'| {fid} | {f["portfolio_value_pln"]} | {f["book_cash_pln"]} | '
                     f'{f["management_fee_accrual_pln"]} | {f["nav_pln"]} | '
                     f'{f["nav_per_unit_pln"]} | {f["exception_count"]} | {f["review_status"]} |')
    lines.extend(["", "## Exception register", "", "| Fund | Type | Reference | Difference | Status | Follow-up |",
                  "|---|---|---|---|---|---|"])
    for e in report["exceptions"]:
        lines.append(f'| {e["fund"]} | {e["type"]} | {e["reference"]} | {e["difference"]} | {e["status"]} | {e["explanation"]} |')
    lines.extend(["", "## Review procedure", "",
                  "1. Compare transaction IDs and settlement dates between the fund cash ledger and custodian extract.",
                  "2. Investigate holdings quantity breaks before treating valuations as final.",
                  "3. Replace stale input prices with dated, reviewable evidence (no silent substitutions).",
                  "4. Check fee calculation and NAV arithmetic; confirm share-class totals reconcile.",
                  "5. Escalate unresolved items; **do not release** the sample FUND-A valuation.", "",
                  "## Small extensions", "",
                  f'Bond XIRR: {report["bond"]["dated_xirr"]:.4%}; review threshold: 10%.',
                  f'Private capital: investor closing balances total {report["private_capital"]["sum_investor_capital_pln"]} PLN and reconcile to fund-level NAV.', "",
                  "## Data and assumptions", "",
                  "Results use the illustrative CSV records in `data/`, with a 30/365 fee basis and a three-calendar-day price-review threshold.",
                  ""])
    (out / "month_end_control_pack.md").write_text("\n".join(lines), encoding="utf-8")
    print(f'Created {out / "month_end_control_pack.md"}')
    print(f'Created {out / "validation_summary.json"}')


if __name__ == "__main__":
    main()
