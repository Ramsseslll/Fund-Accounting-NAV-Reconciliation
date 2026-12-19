# Methodology and source notes

**Model date:** 30 November 2026. **Reference research reviewed:** 19 December 2026.

## Calculation method

1. **Investments:** sum book quantity × the corresponding dated price, in PLN.
2. **Book cash:** sum posted fund-book cash movements.
3. **Pre-fee net assets:** investment value + book cash + receivables − payables − other expenses.
4. **Fee accrual:** pre-fee net assets × annual management-fee rate × 30 / 365.
5. **NAV:** pre-fee net assets − accrued fee. **NAV per unit:** NAV ÷ outstanding units.
6. **Share classes:** distribute fund NAV in proportion to units outstanding; reconcile allocation totals to fund NAV.
7. **Cash:** compare book and custodian cash at transaction level; unmatched amounts remain in the exception register.
8. **Holdings:** compare quantities by security identifier. **Price:** identify valuations older than the configured three-calendar-day threshold.
9. **Bond yield:** calculate XIRR from purchase outflow and dated coupon/redemption receipts; Python independently finds a root for the sample cash flows.
10. **Private capital:** track investor contributions, distributions and gain allocations; reconcile the sum of closing capital accounts to the fund-level NAV.

## Input provenance and conventions

All cash, holdings, prices, balances and investors in `data/` are **illustrative inputs** assembled for this model. They are not sourced from actual fund accounts. The reference links below inform calculation concepts, not the numerical values of the scenario. The project is denominated in PLN and has no FX conversions.

The **three-calendar-day price threshold** and the **30/365 fee basis** are model parameters, not universal accounting or regulatory requirements. The yield sheet calculates a dated cash-flow IRR; it does not implement a full effective-interest amortized-cost schedule. The PivotTable sheet provides source data for an optional Excel PivotTable and does not contain a prebuilt pivot.

## References

| Topic | Reference | Role in the model |
|---|---|---|
| Net asset value | https://www.investor.gov/introduction-investing/investing-basics/glossary/net-asset-value | Assets less liabilities, NAV per share |
| Fund custody/oversight context | https://www.esma.europa.eu/publications-and-data/interactive-single-rulebook/ucits/article-22 | Rationale for checking cash and securities records |
| Irregular cash-flow return | https://support.microsoft.com/en-us/excel/functions/xirr-function | Excel XIRR and 365-day basis |
| Security matching | https://support.microsoft.com/en-gb/excel/functions/xlookup-function | XLOOKUP use in workbook |
| Conditional aggregation | https://support.microsoft.com/en-gb/excel/functions/sumifs-function | SUMIFS fund-level totals |
| Investor call/distribution concepts | https://ilpa.org/industry-guidance/templates-standards-model-documents/ilpa-templates-hub/ilpa-capital-call-distribution-template/ | Context for investor capital movements |

## Verification

The Python validator calculates the same scenario from CSV input independently of the workbook formulas. The test suite checks NAV and fees, custody exceptions, stale-price detection, share-class total reconciliation, private capital roll-forward and XIRR. Workbook integrity tests also check that the expected sheets and formula functions exist.
