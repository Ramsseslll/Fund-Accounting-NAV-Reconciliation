"""Independent NAV, fee and reconciliation checks against CSV inputs."""
from __future__ import annotations

import csv
import json
from datetime import date
from decimal import Decimal, ROUND_HALF_UP
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
DATA = ROOT / "data"
AS_OF = date(2026, 11, 30)
STALE_CALENDAR_DAYS = 3  # Model-specific price-review threshold.
CENT = Decimal("0.01")


def D(value: str | float | int | Decimal) -> Decimal:
    return Decimal(str(value))


def money(value: Decimal) -> Decimal:
    return value.quantize(CENT, rounding=ROUND_HALF_UP)


def load(name: str, data_dir: Path = DATA) -> list[dict[str, str]]:
    with (data_dir / name).open(newline="", encoding="utf-8") as fp:
        return list(csv.DictReader(fp))


def xirr(cashflows: list[tuple[date, Decimal]]) -> float:
    """Bisection reference for irregular-dated cash flows (365-day basis).

    Used for the case's dated purchase and redemption cash flows.
    """
    if not cashflows or not (any(v < 0 for _, v in cashflows) and any(v > 0 for _, v in cashflows)):
        raise ValueError("XIRR needs both a negative and a positive cash flow")
    start = min(t for t, _ in cashflows)

    def npv(rate: float) -> float:
        return sum(float(v) / (1 + rate) ** ((dt - start).days / 365.0) for dt, v in cashflows)

    lo, hi = -0.9, 2.0
    if npv(lo) * npv(hi) > 0:
        raise ValueError("Could not bracket an XIRR root for this example")
    for _ in range(120):
        mid = (lo + hi) / 2
        if npv(mid) > 0:
            lo = mid
        else:
            hi = mid
    result = (lo + hi) / 2
    if abs(npv(result)) > 1e-6:
        raise ArithmeticError("XIRR did not converge")
    return result


def build_summary(data_dir: Path = DATA) -> dict:
    funds = load("funds.csv", data_dir)
    holdings = load("holdings.csv", data_dir)
    cash = load("cash_ledger.csv", data_dir)
    classes = load("share_classes.csv", data_dir)
    report: dict = {
        "as_of": AS_OF.isoformat(),
        "currency": "PLN",
        "data_basis": "illustrative inputs",
        "funds": {},
        "exceptions": [],
    }

    for fund in funds:
        fid = fund["fund"]
        fund_holdings = [h for h in holdings if h["fund"] == fid]
        fund_cash = [t for t in cash if t["fund"] == fid]
        fund_classes = [c for c in classes if c["fund"] == fid]

        portfolio_value = money(sum((D(h["book_quantity"]) * D(h["price_pln"]) for h in fund_holdings), D(0)))
        book_cash = money(sum((D(t["book_amount_pln"]) for t in fund_cash), D(0)))
        custody_cash = money(sum((D(t["custody_amount_pln"]) for t in fund_cash), D(0)))
        cash_difference = money(book_cash - custody_cash)

        for tx in fund_cash:
            diff = money(D(tx["book_amount_pln"]) - D(tx["custody_amount_pln"]))
            if diff:
                report["exceptions"].append({
                    "fund": fid, "type": "CASH", "reference": tx["transaction_id"],
                    "difference": str(diff), "status": "OPEN",
                    "explanation": "Book and custodian posting mismatch; check settlement evidence",
                })
        for holding in fund_holdings:
            qdiff = D(holding["book_quantity"]) - D(holding["custody_quantity"])
            if qdiff:
                report["exceptions"].append({
                    "fund": fid, "type": "HOLDING", "reference": holding["security_id"],
                    "difference": str(qdiff), "status": "OPEN",
                    "explanation": "Quantity mismatch; check trade/custody records",
                })
            age = (AS_OF - date.fromisoformat(holding["price_date"])).days
            if age > STALE_CALENDAR_DAYS:
                report["exceptions"].append({
                    "fund": fid, "type": "PRICE", "reference": holding["security_id"],
                    "difference": f"{age} calendar days", "status": "OPEN",
                    "explanation": "Price exceeds 3-calendar-day review threshold",
                })

        pre_fee_assets = (portfolio_value + book_cash + D(fund["receivables"])
                          - D(fund["other_payables"]) - D(fund["other_expenses"]))
        annual_rate = D(fund["management_fee_rate_annual"])
        days = D(fund["accrual_days"])
        fee = money(pre_fee_assets * annual_rate * days / D(365))
        nav = money(pre_fee_assets - fee)
        units = D(fund["shares_outstanding"])
        nav_per_unit = (nav / units).quantize(Decimal("0.0001"), rounding=ROUND_HALF_UP)
        previous_nav = D(fund["previous_nav_per_unit"])
        returns = ((nav_per_unit / previous_nav) - D(1)) * D(100)

        class_units = sum((D(c["units"]) for c in fund_classes), D(0))
        if class_units != units:
            raise ValueError(f"Share-class total for {fid} ({class_units}) != total shares ({units})")
        allocations = []
        assigned = D(0)
        for ix, c in enumerate(fund_classes):
            alloc = money(nav - assigned) if ix == len(fund_classes) - 1 else money(nav * D(c["units"]) / units)
            assigned += alloc
            allocations.append({"class": c["share_class"], "units": c["units"], "allocated_nav_pln": str(alloc)})

        exception_count = sum(e["fund"] == fid for e in report["exceptions"])
        report["funds"][fid] = {
            "portfolio_value_pln": str(portfolio_value),
            "book_cash_pln": str(book_cash),
            "custody_cash_pln": str(custody_cash),
            "cash_difference_pln": str(cash_difference),
            "receivables_pln": fund["receivables"],
            "other_payables_pln": fund["other_payables"],
            "other_expenses_pln": fund["other_expenses"],
            "management_fee_accrual_pln": str(fee),
            "nav_pln": str(nav),
            "shares": fund["shares_outstanding"],
            "nav_per_unit_pln": str(nav_per_unit),
            "illustrative_change_from_prior_nav_pct": str(returns.quantize(Decimal("0.01"))),
            "exception_count": exception_count,
            "review_status": "REVIEW — DO NOT RELEASE" if exception_count else "CLEAR",
            "share_class_allocations": allocations,
        }

    bond_cashflows = [(date.fromisoformat(row["payment_date"]), D(row["cash_flow_pln"]))
                      for row in load("bond_cashflows.csv", data_dir)]
    report["bond"] = {
        "type": "fixed-rate bond cash flows",
        "dated_xirr": round(xirr(bond_cashflows), 8),
        "basis": "365-day dated cash flows (matches Excel XIRR convention)",
        "review_threshold": 0.10,
    }
    report["bond"]["above_threshold"] = report["bond"]["dated_xirr"] > report["bond"]["review_threshold"]

    p = load("private_fund.csv", data_dir)[0]
    private_nav = money(D(p["investment_values_pln"]) + D(p["cash_pln"]) +
                        D(p["receivables_pln"]) - D(p["liabilities_pln"]))
    investors = load("private_capital.csv", data_dir)
    opening = sum((D(i["opening_capital_pln"]) for i in investors), D(0))
    calls = sum((D(i["capital_calls_pln"]) for i in investors), D(0))
    distributions = sum((D(i["distributions_pln"]) for i in investors), D(0))
    gain = private_nav - opening - calls + distributions
    investor_results = []
    allocated = D(0)
    for ix, i in enumerate(investors):
        portion = (gain - allocated) if ix == len(investors) - 1 else money(gain * D(i["ownership_weight"]))
        portion = money(portion)
        allocated += portion
        closing = (D(i["opening_capital_pln"]) + D(i["capital_calls_pln"]) -
                   D(i["distributions_pln"]) + portion)
        investor_results.append({"investor": i["investor"], "allocated_gain_pln": str(portion),
                                 "closing_capital_pln": str(money(closing))})
    investor_total = sum((D(i["closing_capital_pln"]) for i in investor_results), D(0))
    report["private_capital"] = {
        "fund_nav_pln": str(private_nav), "net_valuation_gain_and_income_pln": str(gain),
        "sum_investor_capital_pln": str(money(investor_total)),
        "reconciles": money(investor_total) == private_nav,
        "investors": investor_results,
        "allocation_method": "pro-rata by ownership weight",
    }
    return report


def main() -> None:
    result = build_summary()
    print(json.dumps(result, indent=2, ensure_ascii=False))


if __name__ == "__main__":
    main()
