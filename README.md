# Fund Accounting, NAV & Reconciliation

## Quick start — GUI and terminal

**Local interactive dashboard** (Python 3.11+ recommended; for an isolated `.venv`, follow [README_GUI.md](README_GUI.md)):

```bash
python -m pip install -r requirements-gui.txt
python gui_app.py
```

The interface opens in your browser at `http://127.0.0.1:7860`. Select **Run analysis**, then inspect tables and reports or download available exports. The terminal-only workflow is preserved:

```bash
python -m src.controls
python -m src.make_report
```

**Important:** Original workbook and presentation deliverables are fixed illustrative scenarios, not live reconciled ledgers. Re-running the Python analysis refreshes the applicable text/CSV/JSON outputs; it does not re-author Excel, PDF, DOCX or PowerPoint. See [GUI instructions](README_GUI.md) and [quality/review notes](docs/release_quality.md) for precise file behaviour.

An Excel-led fund accounting model with Python-based checks for valuation, cash and holdings reconciliation, fee accruals, exception tracking and month-end reporting.

The project brings several routine fund-operations calculations into one connected workflow. It uses two self-contained example funds, with deliberately mismatched records to demonstrate how exceptions are identified and carried through to the reporting pack.

![Fund Accounting, NAV & Reconciliation — overview](reports/nav_dashboard_overview.png)

## Project highlights

- **NAV calculations:** value equity and bond holdings, combine cash and working-capital balances, calculate a management-fee accrual, and derive NAV and NAV per unit.
- **Cash reconciliation:** compare book and custodian amounts at transaction level and identify unmatched movements.
- **Holdings and price controls:** compare recorded quantities and flag prices that exceed the chosen freshness threshold.
- **Exception reporting:** log open items with references, amounts and follow-up actions; distinguish review-required results from clear controls.
- **Additional calculations:** allocate NAV across share classes, calculate a bond yield from dated cash flows using `XIRR`, and reconcile a three-investor capital-account roll-forward.
- **Validation:** recalculate source-data results using Python's standard library and run automated unit and workbook-structure checks.

## Results snapshot | 30 November 2026

| Measure | Fund A | Fund B |
|---|---:|---:|
| Portfolio value (PLN) | 20,600.00 | 15,500.00 |
| Book cash (PLN) | 12,500.00 | 13,000.00 |
| Management-fee accrual (PLN) | 32.63 | 21.09 |
| Calculated NAV (PLN) | **33,052.37** | **28,488.91** |
| NAV per unit (PLN) | **10.3289** | **10.1746** |
| Open exceptions | **3** | **0** |
| Control status | **REVIEW** | **CLEAR** |

For Fund A, the reconciliation identifies a **PLN 500 cash discrepancy**, a **one-share holdings difference**, and a **six-day-old price** exceeding the case's three-day review threshold. The calculated NAV remains marked for review while these items are unresolved.

## Explore the workbook

Open [`workbook/fund_accounting_nav_case.xlsx`](workbook/fund_accounting_nav_case.xlsx) in Excel 365 or Excel 2021+ and start on the `START_HERE` sheet.

| Worksheet | Purpose |
|---|---|
| `START_HERE` | Overview, key results and navigation |
| `Inputs`, `Prices` | Fund parameters, prices and reference dates |
| `Holdings`, `Cash_Ledger` | Investment records and cash movements |
| `NAV_Workings` | Asset values, expense accruals and NAV per unit |
| `Share_Classes` | Share-class NAV allocations |
| `Reconciliation` | Cash, holdings and price exceptions |
| `Control_Pack` | Month-end review and status summary |
| `Bond_Yield` | Dated bond cash flows and Excel `XIRR` |
| `Private_Capital` | Investor capital movements and fund-level roll-forward |
| `Pivot_Practice` | Transaction data prepared for a PivotTable |
| `Sources` | Method references and input provenance |

**Workbook conventions:** blue numbers denote inputs; green values indicate links between sheets. The workbook calculates from the provided scenario records. The Python script checks the corresponding CSV inputs independently; it does not read Excel formulas.

## Run the Python checks

The Python checker uses the standard library only. From the repository root:

```bash
python -m unittest discover -s tests -v
python -m src.controls
python -m src.make_report
```

The final command refreshes `reports/month_end_control_pack.md` and `reports/validation_summary.json` from the CSV inputs.

## Repository structure

```text
.github/workflows/tests.yml       Automated validation workflow
data/                            Reference CSV inputs
workbook/                        Excel fund accounting model
src/                             Python NAV and reconciliation checks
tests/                           Unit and workbook integrity tests
reports/                         NAV dashboard and month-end control pack
docs/                            Method notes and control procedure
```

## Model assumptions and data

This is a self-contained **illustrative dataset**: the fund positions, prices, cash transactions and investor balances are supplied in `data/`, rather than drawn from a live accounting system. Values are in PLN. The model uses a 30/365 fee accrual and a three-calendar-day price-review threshold, both specified as case assumptions. The bond and private-capital sheets are separate, compact calculations.

For a breakdown of the formulas and source references, see [methodology and sources](docs/research_notes.md) and the [control procedure](docs/control_procedure.md).

## References

- [SEC Investor.gov — Net Asset Value](https://www.investor.gov/introduction-investing/investing-basics/glossary/net-asset-value)
- [ESMA — UCITS Article 22](https://www.esma.europa.eu/publications-and-data/interactive-single-rulebook/ucits/article-22)
- [Microsoft — XIRR](https://support.microsoft.com/en-us/excel/functions/xirr-function)
- [Microsoft — XLOOKUP](https://support.microsoft.com/en-gb/excel/functions/xlookup-function)
- [Microsoft — SUMIFS](https://support.microsoft.com/en-gb/excel/functions/sumifs-function)
- [ILPA — Capital Call & Distribution Template](https://ilpa.org/industry-guidance/templates-standards-model-documents/ilpa-templates-hub/ilpa-capital-call-distribution-template/)

## Interactive dashboard

Run the Python analysis with a local browser interface:

```bash
python -m pip install -r requirements-gui.txt
python gui_app.py
```

Full setup and usage: [README_GUI.md](README_GUI.md).
