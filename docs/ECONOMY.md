# From $5 to a few trillion dollars

Status: proposed accounting and pacing model. The $5 opening is a user-origin candidate; a few trillion is the user's desired scale. All amounts and hours here are illustrative game tuning, not economic forecasts or real aerospace budgets.

## The main design problem

A $3T goal cannot be balanced as a long sequence of small wage multipliers. At a constant net $1M/minute it takes 50,000 hours. The game needs qualitatively new earning capacity: employment → ownership → networks → large contracts → an aerospace tycoon operation.

Early work must remain emotionally important without remaining financially optimal forever. A food stand can become the crew's catering operation or familiar home base. It does not need to remain the highest cash-per-minute action after the crew owns an engine factory.

The latest [career progression proposal](CITY_PROGRESSION.md) adds seven chapters and explicit net crew income bands per real minute. It explains the transitions through skills, equipment, ownership, staffing, external markets, and industrial capacity. These are proposed earning envelopes rather than a simulated campaign curve. They do not replace accounting rules or establish a campaign duration.

## What counts as money

Track these separately:

| Measure | Meaning | Can it pay a rocket invoice? |
| --- | --- | --- |
| Gross revenue | Sales before costs | Only the remaining cash after settlement |
| Operating profit | Revenue minus relevant operating costs | Usually, if available and not reserved |
| Available cash | Funds currently spendable | Yes |
| Reserved cash | Committed to an activity/order | No, unless cancelled under its rules |
| Enterprise value | An estimate of a business's worth | No; sale or financing is a separate transaction |
| Debt | A liability with repayment obligations | Borrowing creates cash and a liability, not profit |
| Shares | An investment position | Only after a valid sale, or through earned dividends |
| Program funds committed | Money actually spent or escrowed for the rocket | Counts toward the appropriate milestone once |

UI should show personal cash, available crew cash, pending commitments, and rocket progress separately. Avoid a single ambiguous "$3T net worth" target that can be met by valuing the player's own company optimistically.

Recommended win condition: complete the funded program stages and technical requirements. The illustrative $3T is cumulative program funding, not a requirement to hold $3T idle in a bank account after already building a rocket.

## Opening with $5 and scratchers

Candidate: $5 personal money per starting character; crew venture balance starts at $0. This makes a 2–4-player opening a $10–$20 crew total, so test both crew sizes. The exact per-character/per-crew rule remains open. Persist any starter grant once; joining, reconnecting, recreating a cosmetic character, or loading another door must not mint a second allowance. Late-joining behavior needs an explicit rule before implementation.

Scratchers spend fictional earned money only. The small example in the analysis tool uses a $1 ticket, with $0/$1/$3/$20 prizes at 65%/25%/9%/1%. Expected gross return is $0.72 per $1 ticket. These odds are invented for discussion, not recommended final balance or researched lottery odds.

Buying five such tickets returns $3.60 on average, with an 11.60% chance all five pay nothing. Therefore, a scratcher-only opening can easily lock out a player if work requires an entry fee. Keep at least one zero-cost gas-station task available with a clear marker. A jackpot never gates the main game.

**Latest direction:** the opening should support a substantial incremental/progression activity with deliberately profitable upgrades or durable collection gains. The negative-return example above remains an illustration, not selected balance. See [OPENING_SCRATCHER.md](OPENING_SCRATCHER.md) for candidate models; simulate bankroll distributions and upgrade states before choosing one.

On purchase, the host deducts the price and creates one immutable ticket ID with a committed outcome. Reveal input changes presentation, not probability. If disconnect happens during a reveal, the player sees the same ticket after rejoining. If the result has settled, a repeated reveal returns the existing receipt. Define whether cash pays immediately or upon claiming; either is acceptable if the transaction is durable and idempotent.

## Session economy

Proposed baseline: passive businesses and manufacturing advance only while the host world is running. No unattended real-time accumulation for the first release. Use the host's world simulation ticks, not guest clocks or wall-clock differences. This avoids pressure to log in every day and simplifies crew-world consistency.

An average business period follows:

`sold_units = min(demand, staffed_capacity, available_stock)`

`net = sales - materials - wages - rent - utilities - waste - maintenance - configured_fees`

These are explanations, not a complete implementation. Define rounding, inventory cost basis, staff schedules, reservations, and what happens during a shortage before production. Negative operating profit may draw from an explicit reserve; it must not silently spend every player's personal balance.

Demand depends on district events, price, quality, trust, and limited campaign effects. Use saturation and diminishing returns so marketing does not create infinite demand. Shared demand is calculated once by the host; it is not multiplied by the number of players watching the counter.

## Earlier five-phase pacing experiment

This worksheet predates the expanded seven-chapter career proposal. Preserve it as an arithmetic illustration; its 24.17-hour result is not a forecast for the new income bands. Recalibrate a campaign simulation after job cycles, capex, reinvestment, and unlocks are selected.

The analysis worksheet uses these aggregate crew net-income assumptions:

| Phase | Incremental spending | Average crew net/minute | Main source of leverage |
| --- | ---: | ---: | --- |
| Street foothold | $25K | $100 | Skill, equipment, first license |
| Local businesses | $2M | $10K | Staffed operations and contracts |
| District network | $200M | $1M | Logistics, demand, commercial scale |
| Industrial/aerospace entry | $20B | $100M | Factories, licensing, major contracts |
| Mars program | $3T | $5B | Aerospace production and launch services |

At those **average** rates, direct earning time totals about 24.17 hours. This excludes travel, unlock delays, failed runs, reinvestment timing, and progression within each phase. It does not prove a 25–40-hour campaign will work. Net phase rates are intended average rates after costs, not starter payouts. Their economic jumps need narrative and mechanical justification through contracts, industrial capacity, and fictional setting scale.

Doubling aggregate crew income halves this worksheet's earning time. Four times the rate produces about 6.04 hours, showing why multiplayer balance cannot simply pay four full single-player rewards for a shared job. Conversely, suppressing rewards so co-op never feels more productive would make collaboration pointless. Measure actual effort and fun before choosing a curve.

Co-op starting hypotheses: crew-operated jobs have one shared contract payout plus explicit role bonuses; independent jobs each pay their own earned result; business capacity follows actual staff/equipment; rocket cost is per crew campaign, not multiplied silently after a friend joins. Offer transparent difficulty/pace presets if different crew sizes need different campaign lengths.

## Example $3T program envelope

Research/demonstrations $300B; propulsion $700B; airframe/facilities $500B; crew systems $400B; launch/logistics $600B; program reserve $500B. Total: $3T. These allocations explain milestones; they are NOT estimates of real engineering costs.

Earlier business investments remain separate spending. The worksheet's total spending therefore exceeds $3T. Do not count buying an engine factory and then spending its full resale value as two independent contributions to the same rocket milestone.

## Sinks, risk, and recovery

Useful sinks change choices: tooling, staff training, extra production bays, inventory buffers, quality-control upgrades, contracts, experiments, and facilities. Decorative personalization can offer optional spending without making it a campaign tax.

Avoid mandatory recurring losses so high that a casual crew returns to a dead campaign. Provide low-risk work, a sellable nonessential asset, refinancing limits, or a bounded recovery contract. Default failure should lose a visible stake or consume time, not erase the whole city. A difficult mode can add harsher risk later if deliberately designed.

Casino and stock gains must not bypass every progression gate. Cap stakes/exposure, avoid unlimited borrowing, and price large trades with liquidity in mind. Aerospace contracts need capacity, delivery evidence, costs, and counterparty limits; a repeatedly clicked contract button cannot create trillions from nothing.

## Precision and transaction requirements

- Use signed 64-bit integer cents in the simulation. Proposed maximum per balance: $10T = 1,000,000,000,000,000 cents. Handle the cap explicitly; never wrap a positive amount negative.
- Validate inputs before conversion and arithmetic. Check multiplication intermediates, basis-point rates, inventory quantities, and elapsed-time products; final results fitting in 64 bits does not mean intermediate expressions fit.
- Store/transport monetary fields as validated decimal strings when using JSON, avoiding floating-point number conversion across engines/tools. Keep formatting separate from the stored integer.
- Define rounding consistently and retain fractional-cent remainders where periodic accrual would otherwise reward repeated restarts.
- Host serializes financial commands. A transaction reserves/debits and credits under one domain operation, with transaction ID, world revision, and an idempotent receipt.
- Preserve a balanced ledger: an activity reward has an explicit system/source entry; a transfer conserves money; a refund cannot exceed its reservation. Record supply creation and consumption deliberately.
- Deduplication must survive save/reload. A short in-memory cache alone cannot stop a retried completed contract after a restart.
- Validate imported saves and snapshots. A client-supplied `balance`, `price`, `timestamp`, or `winner` is never authority.

## What to measure next

Run a spreadsheet/simulation with reinvestment, unlocks, variable success, travel, inventory, debt, contract risk, and 1/2/4-player behaviors. Test: cautious worker, gambler who loses $5, optimizer, casual crew, disconnected guest, and owner who spends too aggressively. Track time to first earnings, first ownership, automation, first rocket part, and completion; also track idle time and repetitive inputs.

Only playtesting can show whether the late-game numbers feel earned. The included code checks arithmetic and sensitivity for an invented scenario; it is not a validated balance model or security test.
