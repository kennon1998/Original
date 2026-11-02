# Economy scenario results

Generated with `python3 tools/economy_scenarios.py`.

Invented design inputs. This is a static sensitivity worksheet, not a playtest,
a stochastic campaign simulation, or a claim about real rocket costs.

## Piecewise pacing illustration

The rate is average net disposable crew income during that phase, not a starting wage.
Unlocks, operating costs, purchases, and time outside earning are NOT simulated.

| Phase | Phase spending | Average net $/minute | Implied hours |
| --- | ---: | ---: | ---: |
| Street foothold | $25,000 | $100 | 4.17 |
| Local businesses | $2,000,000 | $10,000 | 3.33 |
| District network | $200,000,000 | $1,000,000 | 3.33 |
| Industrial/aerospace entry | $20,000,000,000 | $100,000,000 | 3.33 |
| Mars program | $3,000,000,000,000 | $5,000,000,000 | 10.00 |

Total phase spending: $3,020,202,025,000.
Total implied earning time: 24.17 hours.

## Crew-income sensitivity

Multiplier changes aggregate crew net income; it does not predict co-op scaling.

| Net income multiplier | Implied earning hours |
| ---: | ---: |
| 0.5x | 48.33 |
| 1x | 24.17 |
| 2x | 12.08 |
| 4x | 6.04 |

## Funding $3T at a fixed rate

| Net $/minute | Hours for $3T |
| ---: | ---: |
| $100 | 500,000,000.00 |
| $1,000,000 | 50,000.00 |
| $1,000,000,000 | 50.00 |
| $5,000,000,000 | 10.00 |

## Invented scratch-ticket illustration

A $1 ticket pays $0 (65%), $1 (25%), $3 (9%), or $20 (1%).
Expected gross payout per ticket: $0.72.
Expected net per ticket: $-0.28.
Spending all $5 on five independent $1 tickets gives expected returned cash $3.60.
Probability all five return $0: 11.60%.
These outcomes require a free-to-start recovery job; gambling is not a required income route.

## $3T rocket allocation

| Category | Illustrative budget |
| --- | ---: |
| Research and demonstrations | $300,000,000,000 |
| Propulsion | $700,000,000,000 |
| Airframe and facilities | $500,000,000,000 |
| Crew systems and life support | $400,000,000,000 |
| Launch and logistics | $600,000,000,000 |
| Program reserve | $500,000,000,000 |

In-memory money proposal: signed 64-bit integer cents, capped at $10T per balance.
Store money as validated decimal strings in JSON; check intermediate arithmetic before multiplication.
The report does not implement transactions, networking, persistence, or game balancing.
