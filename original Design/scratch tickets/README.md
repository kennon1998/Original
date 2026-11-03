# Scratch tickets — system and four designs

Design proposal v1 · November 2, 2026 · Little City working project label

This packet designs the gas-station scratch-ticket activity and the four individual tickets shown in the user's counter reference. The names, colors, display order and overall character come from that image. Prices, rules, dimensions, payouts and progression below are new proposals. They have not been approved or playtested. The source notebook is background; this packet does not change its recorded decisions.

## Files

- `01-double-oops-concept.png` — blue, matching pairs.
- `02-gold-teeth-concept.png` — gold/black, count gold teeth.
- `03-big-maybe-concept.png` — purple, match a target number.
- `04-luck-ish-concept.png` — green, cash leaves and multiplier.
- `counter-reference-user.png` — unchanged copy of the supplied visual anchor.
- `ticket-catalog.json` — prices, complete outcome weights, reveal fields, examples and progression settings.
- `CLAUDE_TASK.md` — bounded asset/prototype handoff, with required checks.
- `verify-balance.mjs` / `balance-check.json` — reproducible arithmetic and illustrative bankroll stress checks.
- `generation-prompts.json` — complete prompts; built-in image_gen was used.

The PNGs are full-face concept art with intact foil printed into the image. They are useful appearance references, not a completed layered scratch material, a UV-verified texture kit, or a playable game. Production needs separate static print, variable result, foil and mask layers. Four independent 1024 × 1536 images were generated and visually reviewed.

## Player experience

Walk up to the familiar cream-topped red counter. The four tickets sit in the same black angled rack as the supplied reference, left to right: **Double Oops, Gold Teeth, Big Maybe, Luck-ish**. All four remain visible; unavailable tickets show an unlock requirement when inspected. Nothing changes in the counter's established silhouette.

The player inspects a ticket, sees its price/rules/complete payout chances, buys one, takes it to the counter's clear surface or a nearby ledge, scratches it, and collects the result. The clerk scans the completed ticket; the register shows base prize, any loyalty rebate and net change separately. The player can then buy again, save, take a station job or leave for the city. There is no forced sequence of purchases or win required to leave.

The main choices are **which stake to risk, which progression perk to use, and when to convert cash into something lasting**. The scratching itself provides tactile pleasure and a shared moment with friends; speed, pattern and tool choice do not change the result.

### First visit and recovery

Propose $5 personal cash per player, granted once per world/player identity. Begin with Double Oops available and a permanently accessible free stocking/cleanup job. Late joiners use the same one-time rule; reconnecting or changing appearance cannot repeat the grant.

The job costs $0, targets roughly 30 seconds, awards $2 and 2 station reputation, and can be repeated. These are tuning values. Use separately assigned job instances when friends work at once; two players cannot both claim one completed task. The clerk offers it after insufficient funds without a modal interruption. There is no debt, recovery fee, calendar wait or loss of earned unlocks.

The first purchase includes a short optional instruction overlay and free Reveal All. Do not secretly force the first paid ticket to win. If a scripted teaching example is needed, label it a free practice ticket with no spend, payout or progression.

## Four distinct tickets

| Ticket | Price | Printed top prize | Rule | Reason to choose it |
| --- | ---: | ---: | --- | --- |
| Double Oops | $1 | $20 | Match a pair in either of two rows; add winning row prizes | Cheapest entry, most frequent base payouts, two short reveals |
| Gold Teeth | $2 | $100 | Count GOLD among eight teeth; pay one count tier | A readable build-up with a count meter and a large tier ladder |
| Big Maybe | $5 | $250 | One target number; six distinct candidate numbers with prizes | A focused number hunt with fewer payouts and a larger ceiling |
| Luck-ish | $10 | $1,000 | Sum four cash leaves, then multiply once by the center | Highest exposure and variance; the clover builds to a final multiplier |

### 1. Double Oops

**Look:** cobalt blue, warm yellow bursts, cream oversized offset title, two dollar-sign bursts and tumbling coins. A zigzag border makes it recognizable even at rack distance. Six silver rectangles form two rows of two symbol fields plus a prize field.

**Rules:** within each row, identical symbols win that row's amount. Two winning rows both pay; cross-row and diagonal matches do not count. Symbols are COIN, BOLT, STAR and BELL, each with a readable name on reveal. Possible total base prizes are $0, $1, $2, $5 or $20. A $1 payout returns the stake; it is not profit.

**Example:** COIN / COIN / $2 plus BELL / BELL / $3 pays $5 total. A nonmatching row pays $0 even if its revealed prize reads $20. Row amounts are not sampled independently of the committed total; the layout must evaluate to a valid published outcome.

**Interaction:** uncover a row, give matching icons a modest outline, show a small running subtotal. Settle only once the whole ticket is resolved. Manual reveal target: 8–12 seconds, purely an animation/usability target.

### 2. Gold Teeth

**Look:** charcoal, warm gold, a crowned gold grin, dense glints and an ornamental border. Eight silver tooth shapes form two rows of four. The grin above is decorative; only the eight numbered silver panels are playable.

**Rules:** each tooth reveals the word GOLD plus a filled gold-tooth symbol, or GAP plus an empty socket symbol. Count GOLD and pay exactly one tier: 0–2 = $0; 3 = $2; 4 = $4; 5 = $8; 6 = $20; 7 = $50; 8 = $100. Lower tiers do not stack.

**Example:** four GOLD and four GAP pays $4. A side caption reads “4 of 8 gold teeth · $4 prize.” The printed tier table stays visible while scratching, and color is never the only distinction. Manual target: 12–18 seconds.

### 3. Big Maybe

**Look:** violet, lavender, yellow accents, an oversized question mark and a stepped border. One large target foil field sits above a 3 × 2 grid. Each grid patch hides its number and associated prize together.

**Rules:** reveal BIG NUMBER and compare it to six distinct numbers in 01–30. If a number matches, pay its associated prize. Because the grid has no duplicates, at most one cell wins. No match pays $0; nonmatching prize amounts have no value. Possible prizes: $5, $10, $25, $100, $250.

**Example:** target 17; grid 04, 23, 17, 09, 28, 12; the 17 cell has $25, so the ticket pays $25. Auto-compare is a free readability aid. Reveal order is unrestricted. Manual target: 14–20 seconds.

### 4. Luck-ish

**Look:** forest/emerald green, gold sparks, a big cream title and one dominant four-leaf clover. Each leaf is a silver cash field; a separate round silver center hides the multiplier. Five scratch regions total, clearly separated by green/gold printed channels.

**Rules:** add all four revealed cash values, including zeros. Multiply that sum once by the center's ×1, ×2 or ×5. No other multiplier or implied symbol bonus exists. Generated totals are restricted to $0, $10, $20, $50, $100, $250 or $1,000.

**Example:** leaves $5 + $0 + $5 + $0 and center ×5 pay $50. A zero leaf sum still pays $0 at ×5. The center can be scratched first; the game may suggest saving it for last but must not force this. Manual target: 12–18 seconds.

## Progression and meaningful upgrades

Station reputation is personal within the host world. Settling any paid ticket, including a zero-prize ticket, gives 1 reputation; the recovery job gives 2. Progress persists after losing cash. Milestones are available through jobs, so buying tickets is optional.

| Reputation | Unlock |
| ---: | --- |
| 0 | Double Oops, free job, all accessibility options |
| 4 | Gold Teeth |
| 6 | Choose a free active perk: Regular or Collector |
| 12 | Big Maybe and a visible city-delivery contact |
| 24 | Luck-ish; optional $25 Counter Club upgrade |

**Regular:** a guaranteed rebate of 10% of the ticket's price, paid when that ticket settles, even when the base prize is $0. **Collector:** 2 reputation per settled ticket instead of 1, with no rebate. Only one perk is active. Switch freely at the counter before the next purchase; a purchased ticket keeps its recorded perk. Neither perk changes the random base prize table.

**Counter Club:** costs $25 once, requires 24 reputation, and raises Regular's rebate from 10% to 15%; it does not add another 15%. Collector remains unchanged. The incremental 5% returns the $25 purchase cost after $500 of eligible future ticket spending, ignoring random base results. Show that clearly in the upgrade description. This makes the upgrade a commitment for frequent players rather than an obvious mandatory purchase. It is account-bound within the world and cannot be resold or claimed twice.

**Collection:** settle five paid tickets in a family to earn its album stamp; settlement counts, not wins. All four stamps unlock a cosmetic plaque for the counter. This has no cash value and never grants real rocket components. Collector increases reputation only, not stamp progress. A later art pass can add alternate scraper looks, ticket backs and a crew photo without hiding economic bonuses in cosmetics.

**Savings:** a voluntary “Set aside cash” action moves a chosen amount to a protected personal savings pocket; ordinary ticket purchases cannot draw from it. Withdrawal is explicit and free. A visible $50 first-savings milestone introduces a city business/job conversation, not property ownership or a compulsory cash sink. Final business prices belong to the broader economy design.

## Proposed payout balance

All values below are invented tuning inputs for fictional earned game currency. Each ticket samples independently with replacement from its published table; the physical stack is visual stock, not a finite prize pool. There is no drought adjustment, hidden luck stat, forced win, adaptive odds, or skill claim attached to scratching.

| Base prize | Double Oops | Gold Teeth | Big Maybe | Luck-ish |
| ---: | ---: | ---: | ---: | ---: |
| $0 | 50% | 56.75% | 65% | 74.10% |
| $1 | 30% | — | — | — |
| $2 | 14.50% | 23% | — | — |
| $4 | — | 13% | — | — |
| $5 | 5% | — | 22% | — |
| $8 | — | 5.50% | — | — |
| $10 | — | — | 8% | 12% |
| $20 | 0.50% | 1.45% | — | 8% |
| $25 | — | — | 3.50% | — |
| $50 | — | 0.25% | — | 3.50% |
| $100 | — | 0.05% | 1.30% | 1.55% |
| $250 | — | — | 0.20% | 0.70% |
| $1,000 | — | — | — | 0.15% |

| Measure | Double Oops | Gold Teeth | Big Maybe | Luck-ish |
| --- | ---: | ---: | ---: | ---: |
| Chance of any positive **base** payout | 50% | 43.25% | 35% | 25.90% |
| Chance of base payout exceeding price | 20% | 20.25% | 13% | 13.90% |
| Average base payout per ticket | $0.94 | $1.885 | $4.575 | $9.35 |
| Average base return / price | 94% | 94.25% | 91.50% | 93.50% |
| Average net with Regular 10% | +$0.04 | +$0.085 | +$0.075 | +$0.35 |
| Average net with Regular + Counter Club 15% | +$0.09 | +$0.185 | +$0.325 | +$0.85 |

Fractional cents above are averages over many integer-cent transactions; no individual ticket awards a fraction of a cent. Perk awards for these four prices are exact cents. The Counter Club column excludes its one-time $25 cost. “WIN UP TO” on the artwork describes the maximum **base** prize; the shop details separately disclose any fixed rebate. A positive average after upgrades does not prevent losing the entire available bankroll.

The free $2/30-second job targets $4 per active minute. Ticket interaction times are usability targets, not an enforced earning-rate throttle: Reveal All can be much faster. Before release, measure purchase/reveal/settlement throughput, especially fully upgraded Luck-ish. If instant reveal makes tickets dominate work, tune the reward model or the common purchasing cadence for every input method; do not slow only the accessibility path. There is no auto-buy loop in this proposal.

The balance script checks the authored tables, rule examples and result-template feasibility. Its seeded bankroll experiments compare fixed tickets/perks, with no jobs, unlocks or upgrade costs. They are stress scenarios, not measured campaign pacing. The historical $0.72-per-$1 example in the notebook does not apply to this packet.

## Reveal, sound and accessibility

- Mouse: hold and drag a coin over foil. Controller: move a large brush with the stick and hold the scratch button. Touch, if supported: direct drag. Brush size is adjustable for free.
- Each region clears automatically after roughly 65% of its own foil is removed. Pixel-edge cleanup is unnecessary. Free Reveal All resolves the same committed ticket and awards the same payout and progression.
- Hold/press assistance and reduced-motion modes are free. Number matching and gold counting have optional automatic labels. Sound, vibration and large-win effects can be reduced independently.
- Use a short paper slide, dry scratch texture, coin tick and register chirp. Audio is supplementary. A partial or break-even return receives a neutral receipt, not a misleading profit celebration.
- Receipt example: “Base prize $2.00 + Regular rebate $0.20 − ticket cost $2.00 = net +$0.20.” Rep and collection increments appear separately. A $0 result remains readable and does not trigger a nag to buy again.
- Scratch dust is a small optional effect over the current ticket. It is not persistent city litter or one mesh per fleck. Scrapers are cosmetic and do not affect odds.

## Purchase, persistence and co-op contract

V1 uses personal spending only. A crew can deliberately transfer money into a player's wallet through the existing economy permissions; touching the rack never draws from shared venture cash. Each ticket has one owner and one payout recipient. Up to four players can use separate tickets without waiting on a shared reveal animation.

**Durable states:** `ISSUED` → `REVEALING` → `READY_TO_CLAIM` → `SETTLED`. Partially scratched tickets can return to inventory. A ticket stays pending if the owner walks away or disconnects; reconnect restores it. No resale, gifting, refund or paid-ticket destruction is included in v1.

1. Client requests a type using an idempotent request ID. Host derives player identity, validates unlock, funds, inventory capacity and vendor range. Reject without charging if any check fails.
2. One atomic purchase commits the debit, unique ticket ID, rules version, rebate/rep snapshot, random base payout and a compatible reveal layout. Save before acknowledging success. A retry returns the original ticket, never a second debit or reroll.
3. Choose the payout bucket first using its integer weight. Build a layout that evaluates to exactly that payout, then verify it. Use validated templates; do not repeatedly resample outcomes until a visually convenient one appears. Store the layout, not just a seed dependent on future generator code.
4. Client scratch input affects appearance only. Hidden results are not transmitted to guests before the corresponding region is revealed. Persist revealed-region flags; fine-grained mask strokes can remain cosmetic. On reconnect, an incomplete region may regain foil, but already disclosed values and the committed outcome cannot change.
5. Reveal All and manual completion reach the same ready state. Choosing Collect settles base prize, rebate, rep and album progress in one transaction with the ticket's settlement flag. Auto-Collect is an optional free setting invoking that same command.
6. Repeated Collect requests return the saved receipt. A crash/reload, assist gesture or second client cannot generate a second payout. Ledger entries distinguish price debit, base prize source and station-rebate source.

Spectators may see public revealed fields. They cannot collect the owner's ticket or receive a copy of its rewards. Optional co-op assistance may request cosmetic scratching on the owner's ticket, but owner settlement and permissions remain unchanged. A player-host can inspect its own process/save; this design protects normal guest commands and crash consistency, not against a malicious host controlling the world.

Amounts use signed integer cents; JSON monetary values are decimal strings. Record `ticket_id`, `world_id`, `owner_id`, `purchase_request_id`, `rules_version`, `price_cents`, `base_payout_cents`, `perk_snapshot`, `rebate_cents`, `rep_award`, `layout`, `revealed_regions`, `state` and `settlement_receipt_id`. Store stable IDs, not client-provided scene paths.

### Layout constraints for the generator

- Double Oops: two rows of two symbols and one amount. Construct zero, one or two matching rows whose prizes sum to the selected total. Losing rows must use distinct symbols. Every winning row has a positive amount; maximum total is $20.
- Gold Teeth: choose the required GOLD count for a positive tier, then uniformly shuffle its positions. For the zero tier choose 0, 1 or 2 GOLD uniformly, then shuffle. Do not alter the $0 bucket's weight when selecting a count.
- Big Maybe: choose a target uniformly in 01–30. For a win, include it exactly once among six unique candidates and place the selected prize under it. For a loss, exclude it. Choose nonwinning amounts independently of their positions from the allowed amounts; never use decoys to decide the actual payout.
- Luck-ish: select among validated `(four amounts, multiplier)` templates for the chosen total, then shuffle leaves. Every allowed total must have at least one valid template. A zero result uses four $0 leaves. All templates evaluate to the same committed total for that ticket. Do not imply independent leaf/multiplier odds; disclose the total payout table.

## Physical asset design

All tickets use one proposed **80 × 120 × 0.35 mm** paper mesh with a very slight optional bow and independent front/back UVs. Dimensions are design starting points, not measurements extracted from the image. At rack distance use the readable title and color; on inspection enlarge the ticket enough to read its complete rules and amounts.

Keep the existing counter and rack. Proposed rack envelope if a fresh rack is needed: 382 mm wide × 180 mm deep × 155 mm tall, approximately 65° face inclination above horizontal, four 86 mm clear pockets, 25 mm clear retaining lip. Derive the final pocket dimensions from the existing model, with clearance for the 80 mm cards. Confirm display order and title visibility; do not widen or rebuild the whole counter just to meet these assumed dimensions.

Provide a **300 × 220 mm** dark teal/charcoal rubber scratch mat with a small dust trough on a clear part of the counter or side ledge. Add one plain 25 mm-diameter coin/scraper and a shallow completed-ticket tray. These are separate movable props. Preserve register access and the clerk's working side.

Production materials: off-white matte paper, colored print, neutral silver latex foil with slight roughness variation, rubber mat, acrylic pocket lips and black coated metal rack. Use modest wear at borders and handling edges; keep result text sharp. Foil highlights must not obscure labels.

Suggested layers are `paper/base print`, `variable symbols and amounts`, `foil mask`, `foil appearance`, and optional local scratch dust. Normal/roughness maps are separate assets if later authored; these PNGs do not contain measured material maps. Match the renderer's conventions when building the actual material.

Back design: warm cream with the family name, price, full rule, base prize table, a variable serial/validation strip and a small fictional-currency note. Rules, prices, field shapes and art come from the same catalog version. Provide a written buy-panel table for odds; do not compress all probabilities into illegible back printing. A barcode-like strip is decorative unless an actual in-game scanner behavior is implemented.

## Scope and verification

Design and four concept images are delivered. No Blender mesh, engine material, networking, persistence or playable scratch system has been built here. `CLAUDE_TASK.md` separates the prop build from the later engine prototype.

For a first playable slice, implement Double Oops end-to-end, the free job, Regular/Collector choice and one durable settlement flow. Exercise failure/retry cases before wiring the other three evaluators. All four art identities are already specified; the prototype order is a production recommendation, not missing design work.

Before calling the system balanced, measure $5 openings, losing streaks, recovery time, perk choice, manual/instant throughput, times to 4/6/12/24 reputation, savings behavior and co-op earning rates. A jackpot is never a prerequisite for these tests or the city career path.
