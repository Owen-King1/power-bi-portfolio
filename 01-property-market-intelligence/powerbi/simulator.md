# Investment Simulator

**Phase 9.7 ready for review**

Open [UKProperty.pbip](project/UKProperty.pbip), refresh if prompted and select Investment Simulator. In Desktop edit mode use Ctrl-click for navigation, Methods & sources and Reset inputs.

## Try a rate change

1. Leave the three illustrative purchases at £200,000 with a 25% deposit, a 25-year term and a five-year hold. The base case earns £1,000 rent and incurs £250 in monthly costs. Its £876.89 repayment leaves a £126.89 monthly shortfall even though projected equity reaches £87,946.
2. Under Base, change Mortgage rate to 0.00%. The monthly payment falls to £500, monthly net rises to £250 and remaining debt falls to £120,000. Check that the conservative and optimistic rows stay unchanged.
3. Set the base deposit to 100% to try a cash purchase. Debt and repayments fall to zero. Change annual growth to see how value and equity move independently of rent.
4. Select **Reset inputs** to restore all 24 assumptions. Expanding or collapsing the sidebar preserves changes. Each dropdown accepts a single value. Search in display units such as 200,000 or 5.35%.

## Read the results

Each case uses its own assumptions and holding period. Compare equal holding periods when comparing cumulative amounts. The scenario names identify editable starting points. They do not guarantee an ordering of outcomes.

- **Payment** is the original fixed monthly mortgage instalment.
- **Monthly net** is rent less operating costs and any payment still due the month after the hold ends.
- **Total cash flow** sums those cash flows over the holding period. It excludes the deposit and sale proceeds.
- **Value** compounds annual price growth. **Debt** is the remaining loan balance. **Equity** is value less debt and includes the initial deposit. Equity can be negative.
- The commentary counts monthly shortfalls across all three cases and reports the base monthly position.

The simulator is independent of market filters and Bank Rate. Rent, operating costs and the mortgage rate stay fixed. Taxes, fees, overpayments and transaction costs are excluded. These scenarios illustrate assumptions and do not predict returns.

## Validation

See [input ranges](dax/review.md) and [calculation conventions](dax/README.md#simulator-boundary). Run [simulator.dax](tests/simulator.dax) in DAX query view after model refresh. Expect 84 passing rows covering six amounts each, within half a penny. The [generator](tests/generate_simulator.py) discounts individual payments and rolls the balance forward month by month. It checks each input separately across all three cases, then tests combined changes, negative equity and a hold beyond maturity. Run the [page tests](../tests/test_simulator.py) with the project test suite.
