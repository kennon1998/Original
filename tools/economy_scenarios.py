"""Small exact-arithmetic design model; not a simulation of a playable game.

Run from repository root: python3 tools/economy_scenarios.py
All inputs are invented design assumptions, not measured player behavior.
"""

from dataclasses import dataclass
from fractions import Fraction


@dataclass(frozen=True)
class Phase:
    name: str
    spending_dollars: int
    average_net_dollars_per_minute: int


PHASES = (
    Phase("Street foothold", 25_000, 100),
    Phase("Local businesses", 2_000_000, 10_000),
    Phase("District network", 200_000_000, 1_000_000),
    Phase("Industrial/aerospace entry", 20_000_000_000, 100_000_000),
    Phase("Mars program", 3_000_000_000_000, 5_000_000_000),
)
ROCKET_ALLOCATIONS = {
    "Research and demonstrations": 300_000_000_000,
    "Propulsion": 700_000_000_000,
    "Airframe and facilities": 500_000_000_000,
    "Crew systems and life support": 400_000_000_000,
    "Launch and logistics": 600_000_000_000,
    "Program reserve": 500_000_000_000,
}
TICKET_PRIZES = ((Fraction(65, 100), 0), (Fraction(25, 100), 1),
                 (Fraction(9, 100), 3), (Fraction(1, 100), 20))


def render() -> str:
    # Input consistency checks protect the report from accidental table edits.
    if sum(p for p, _ in TICKET_PRIZES) != 1:
        raise ValueError("Ticket probabilities must total one")
    if sum(ROCKET_ALLOCATIONS.values()) != 3_000_000_000_000:
        raise ValueError("Rocket allocations must total $3T")
    if any(p.spending_dollars <= 0 or p.average_net_dollars_per_minute <= 0 for p in PHASES):
        raise ValueError("Phase inputs must be positive")

    lines = ["# Economy scenario results", "",
             "Generated with `python3 tools/economy_scenarios.py`.", "",
             "Invented design inputs. This is a static sensitivity worksheet, not a playtest,",
             "a stochastic campaign simulation, or a claim about real rocket costs.", "",
             "## Piecewise pacing illustration", "",
             "The rate is average net disposable crew income during that phase, not a starting wage.",
             "Unlocks, operating costs, purchases, and time outside earning are NOT simulated.", "",
             "| Phase | Phase spending | Average net $/minute | Implied hours |",
             "| --- | ---: | ---: | ---: |"]
    total_hours = Fraction()
    for phase in PHASES:
        hours = Fraction(phase.spending_dollars, phase.average_net_dollars_per_minute * 60)
        total_hours += hours
        lines.append(f"| {phase.name} | ${phase.spending_dollars:,} | ${phase.average_net_dollars_per_minute:,} | {float(hours):.2f} |")
    lines += ["", f"Total phase spending: ${sum(p.spending_dollars for p in PHASES):,}.",
              f"Total implied earning time: {float(total_hours):.2f} hours.", "",
              "## Crew-income sensitivity", "",
              "Multiplier changes aggregate crew net income; it does not predict co-op scaling.", "",
              "| Net income multiplier | Implied earning hours |", "| ---: | ---: |"]
    for multiplier in (Fraction(1, 2), Fraction(1), Fraction(2), Fraction(4)):
        lines.append(f"| {float(multiplier):g}x | {float(total_hours / multiplier):.2f} |")

    lines += ["", "## Funding $3T at a fixed rate", "",
              "| Net $/minute | Hours for $3T |", "| ---: | ---: |"]
    for rate in (100, 1_000_000, 1_000_000_000, 5_000_000_000):
        lines.append(f"| ${rate:,} | {float(Fraction(3_000_000_000_000, rate * 60)):,.2f} |")

    ev = sum(prob * prize for prob, prize in TICKET_PRIZES)
    lines += ["", "## Invented scratch-ticket illustration", "",
              "A $1 ticket pays $0 (65%), $1 (25%), $3 (9%), or $20 (1%).",
              f"Expected gross payout per ticket: ${float(ev):.2f}.",
              f"Expected net per ticket: ${float(ev - 1):.2f}.",
              f"Spending all $5 on five independent $1 tickets gives expected returned cash ${float(5 * ev):.2f}.",
              f"Probability all five return $0: {float(Fraction(65, 100) ** 5) * 100:.2f}%.",
              "These outcomes require a free-to-start recovery job; gambling is not a required income route.", "",
              "## $3T rocket allocation", "",
              "| Category | Illustrative budget |", "| --- | ---: |"]
    lines.extend(f"| {name} | ${value:,} |" for name, value in ROCKET_ALLOCATIONS.items())
    lines += ["", "In-memory money proposal: signed 64-bit integer cents, capped at $10T per balance.",
              "Store money as validated decimal strings in JSON; check intermediate arithmetic before multiplication.",
              "The report does not implement transactions, networking, persistence, or game balancing.", ""]
    return "\n".join(lines)


if __name__ == "__main__":
    print(render(), end="")
