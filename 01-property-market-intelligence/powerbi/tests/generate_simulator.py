"""Generate simulator checks from a month-by-month loan schedule."""
from pathlib import Path

CASES = {
    "Conservative": (200000, 25, 6, 25, 900, 300, -2, 5),
    "Base": (200000, 25, 5, 25, 1000, 250, 2, 5),
    "Optimistic": (200000, 25, 4, 25, 1100, 200, 5, 5),
}
FIELDS = "Purchase Deposit Mortgage Term Rent Costs Growth Holding".split()
FORMATS = ("£{:,}", "{}%", "{:.2f}%", "{}", "£{:,}", "£{:,}", "{:.2f}%", "{}")
OUTPUTS = ("Monthly Repayment", "Monthly Cash Flow", "Cumulative Cash Flow",
           "Projected Value", "Outstanding Debt", "Projected Equity")


def simulate(price, deposit, rate, term, rent, costs, growth, years):
    debt = price * (1 - deposit / 100)
    r = rate / 1200
    months = term * 12
    payment = debt / sum((1 + r) ** -m for m in range(1, months + 1))
    cash = 0
    for month in range(years * 12):
        paid = payment if month < months else 0
        debt = debt * (1 + r) - paid if month < months - 1 else 0
        cash += rent - costs - paid
    value = price * (1 + growth / 100) ** years
    net = rent - costs - (payment if years < term else 0)
    return payment, net, cash, value, debt, value - debt


def runs():
    yield "Defaults", {}
    for case in CASES:
        for i, value in enumerate((315000, 100, 0, 5, 1500, 0, -25, 0)):
            yield f"{case} {FIELDS[i]}", {(case, i): value}
    yield "After maturity", {("Base", 7): 30}
    yield "Negative equity", {("Base", 1): 0, ("Base", 6): -50}
    yield "Mixed", {("Conservative", 0): 165000, ("Base", 2): 5.35, ("Optimistic", 6): 2.75}


def generate():
    rows = []
    for title, changes in runs():
        filters = [f"""TREATAS ( {{ "{FORMATS[i].format(value)}" }}, '{case} {FIELDS[i]}'[Input] )"""
                   for (case, i), value in changes.items()]
        for case, defaults in CASES.items():
            values = [changes.get((case, i), v) for i, v in enumerate(defaults)]
            checks = [f"NOT ISBLANK ( [Sim {key}] ) && ABS ( [Sim {key}] - ( {v:.7f} ) ) < 0.005"
                      for key, v in zip(OUTPUTS, simulate(*values))]
            args = [f'TREATAS ( {{ "{case}" }}, Scenario[Case name] )', *filters]
            rows.append(f'CALCULATETABLE ( ROW ( "Test", "{title}", "Case", "{case}", "Pass",\n    '
                        + " &&\n    ".join(checks) + " ),\n    " + ", ".join(args) + " )")
    return "EVALUATE\nUNION (\n" + ",\n".join(rows) + "\n)\n"


if __name__ == "__main__":
    Path(__file__).with_name("simulator.dax").write_text(generate(), encoding="utf8", newline="\n")
