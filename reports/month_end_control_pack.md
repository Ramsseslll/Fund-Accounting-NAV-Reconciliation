# November 2026 | Fund Accounting Control Pack

**Review date:** 30 November 2026  
**Currency:** PLN

## Fund snapshot (PLN)

| Fund | Portfolio assets | Book cash | Fee accrual | Draft NAV | NAV/unit | Open exceptions | Decision |
|---|---:|---:|---:|---:|---:|---:|---|
| FUND-A | 20600.00 | 12500.00 | 32.63 | 33052.37 | 10.3289 | 3 | REVIEW — DO NOT RELEASE |
| FUND-B | 15500.00 | 13000.00 | 21.09 | 28488.91 | 10.1746 | 0 | CLEAR |

## Exception register

| Fund | Type | Reference | Difference | Status | Follow-up |
|---|---|---|---|---|---|
| FUND-A | CASH | A-INC | 500.00 | OPEN | Book and custodian posting mismatch; check settlement evidence |
| FUND-A | HOLDING | EQ-BETA | 1 | OPEN | Quantity mismatch; check trade/custody records |
| FUND-A | PRICE | BD-GAMMA | 6 calendar days | OPEN | Price exceeds 3-calendar-day review threshold |

## Review procedure

1. Compare transaction IDs and settlement dates between the fund cash ledger and custodian extract.
2. Investigate holdings quantity breaks before treating valuations as final.
3. Replace stale input prices with dated, reviewable evidence (no silent substitutions).
4. Check fee calculation and NAV arithmetic; confirm share-class totals reconcile.
5. Escalate unresolved items; **do not release** the sample FUND-A valuation.

## Small extensions

Bond XIRR: 12.5584%; review threshold: 10%.
Private capital: investor closing balances total 141000.00 PLN and reconcile to fund-level NAV.

## Data and assumptions

Results use the illustrative CSV records in `data/`, with a 30/365 fee basis and a three-calendar-day price-review threshold.
