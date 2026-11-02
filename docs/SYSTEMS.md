# Systems design notebook

All designs below are proposals. This is a framework and initial depth pass, not a claim that each system has a completed specification or implementation.

## Shared rules for every activity

Each activity needs a short beginner loop, at least three meaningful decisions, observable outcomes, progression that changes strategy, and a way to recover. Complexity should unfold through play. Every building uses common interaction, accessibility, session, economy, ownership, and persistence rules.

An activity specification must define:

| Area | Required answers |
| --- | --- |
| Entry | Where is it? Who can start? Does it cost money? Can someone else join? |
| Inputs | Time, inventory, money, skill, equipment, reputation, slot availability |
| Decisions | What tradeoffs exist? What information makes good decisions possible? |
| Execution | Controls, timing, readable state, animation, audio, interruption behavior |
| Result | How does the host determine success, partial success, and failure? |
| Reward | Gross revenue, costs, net payout, skill gain, contacts, heat/reputation |
| Progression | New tactics, harder situations, equipment choices, ownership, staff |
| Co-op | Roles, occupancy, split-activity support, rewards, reconnect, solo fallback |
| Persistence | Start/reservation, consumables, outcome receipt, unlocks, migration |
| Integrity | Validation, replay/duplicate prevention, boundary and concurrency cases |
| Accessibility | Remapping, readable cues, timing aids, alternatives to repeated inputs |
| Tuning | Session length, payout distribution, variance, fatigue, unlock costs |

Reusable lifecycle: available → reserved → running → resolving → settled/cancelled. Each run has a unique ID and one host-authorized result. A cancelled run has explicit refund and consumed-item rules. No client directly supplies a winning score, payout amount, or successful outcome.

## Initial activity catalogue

The original requested activities remain below. [CITY_PROGRESSION.md](CITY_PROGRESSION.md) adds candidate jobs (repair/resale, courier, detailing, fabrication, utilities, warehouse work, construction, and more), their interaction loops, and how existing careers can grow through seven proposed chapters. These are expansion choices, not additional requirements for the first slice.

### 1. Street-food vendor: operational skill and the first business

**Active loop:** buy ingredients → choose a small menu → prepare/stage food → take orders → cook and assemble → deliver → settle the shift. Proposed 3–6-minute shifts, to be tested.

Decisions: prep capacity versus waste; high-margin complicated meals versus quick throughput; ingredient quality versus price; where to place the cart; whether a surge contract is worth understaffing regular customers. Customers communicate patience and preferences through clear cues, not inscrutable randomness.

Mastery comes from station layout, batch timing, complementary recipes, and anticipation. Burnt food, stockouts, and bad service reduce profit; one mistake should not erase a whole shift. Hygiene is a simple meaningful tradeoff, not a hidden gotcha.

Progression: employee → licensed cart → permanent stall → staffed kitchen → catering network. New equipment should enable strategies (batch grill versus precision cooker), not merely inflate stats. Passive operation consumes stock, pays labor, and reports waste, queues, and profit drivers.

Co-op: prep/cook/server/runner roles can be reassigned during a shift. One person can run a reduced menu. Reward the team result with a transparent contribution record; do not punish a necessary low-scoring runner. Ingredients are host-owned inventory, consumed once.

Connections: grocery wholesale, gas-station delivery routes, event concessions, marketing campaigns, launch-day catering. Slice priority: core active loop, alongside the detailed gas-station opening.

### 2. Grocery: stock flow, shelf decisions, and distribution

**Active loop:** inspect delivery → stock prioritized shelves → handle checkout/errors → respond to shortages → settle. Decisions: high-turnover staples versus high-margin specialty goods; shelf location; reorder threshold; queue staffing; markdowns before spoilage.

Mastery comes from demand forecasting and route efficiency rather than memorizing one fast clicking sequence. Recovery includes substitutions and markdowns. A delivery problem should create a choice, not immediately bankrupt the crew.

Progression: stock clerk → shift lead → store owner → wholesaler/distribution hub. Owner play retains inventory, staff, shrinkage, and working-capital choices at a larger scale.

Co-op: stocking, cashier, and delivery roles. An NPC clerk keeps checkout functioning for a lone player. Two players cannot simultaneously sell the last item: host inventory reservation decides the winner and sends a clear rejection to the other.

Connections: food stands, arena concessions, fuel deliveries, rocket-site provisions. Slice scope: a small supplier/stocking interaction, not the full grocery career.

### 3. Boxing and rookie fights: readable combat and promotion

**Active loop:** scout opponent → select training/equipment emphasis → fight rounds → manage recovery → collect purse and reputation. Core choices: spacing, guard, stamina, risk of a committed strike, reading an opponent's tell, and when to disengage.

Start with a small move set: jab, heavy, guard, dodge, movement. Timing and positional reads should beat equipment inflation. Distinct opponents change patterns, not just health. Accessibility options include stronger tells and adjustable input timing where appropriate.

Loss costs a bounded entry fee or time; do not require long recovery chores. A rematch or alternative job keeps progression moving. Ownership adds training schedules, fight cards, audience demand, wages, and safety/venue maintenance.

Co-op: teammates may train, run corners, promote, or supply concessions. These roles need genuine decisions and short optional participation; a player should be free to do another job during a fight. NPC opponents first; PvP is unconfirmed and carries separate fairness work. Host checks stamina, range, cooldowns, hit windows, and round state. Network conditions must not make telegraphs unreadable.

Connections: sponsors, entertainment, food demand, broadcast rights, aerospace publicity. Priority: first expansion after the gas-station/food vertical slice; prototype one rookie match before a full career.

### 4. Casino: controlled fictional risk, not the optimal income engine

**Active loop:** choose a table/game and stake → play a short skill/chance encounter → receive a host-resolved result → decide whether to stop. Use a small number of original or properly researched table rules rather than a casino full of unfinished games.

Decision depth can come from known probabilities, information, bankroll limits, and tournament tactics. Clearly separate games of chance from skill contests. Casino play can have negative expected value; never make a random jackpot a required route to Mars.

Proposed boundaries: fictional earned currency; no purchasable wager chips, cash-out, item-market trading, or player staking against each other. Offer spend/time reminders and easy exits. These design choices do not establish regulatory or Steam compliance; verify the actual implementation and target markets.

Ownership could focus on staffing, entertainment scheduling, licensing, and operating margins. Multiplayer roles favor shared tournaments or cooperative house events without peer-to-peer money extraction. Host randomness and settlement prevent a guest selecting a favorable outcome; a player-host can still alter their own world.

Connections: reputation, entertainment demand, expensive optional social hub. Launch priority: evaluate after core economy; no required jackpot path.

### 5. Street entertainer: performance and audience reading

**Active loop:** choose an act and spot → set up → perform a short sequence → adapt to crowd mood → collect tips and bookings. Decisions: risky trick versus reliable routine, matching audience taste, balancing crowd participation and pacing.

Avoid a single rhythm-game requirement across the whole career. Alternative acts can use timing, movement, or dialogue decisions. Captions and visual beat cues should support players who cannot rely on audio.

Progression: busker → booked performer → touring headliner → venue owner. Passive bookings depend on staff, equipment, reputation, and schedule. Co-op routines can combine complementary acts; solo acts remain viable.

Connections: marketing, fight-night audiences, launch fundraiser, sound/lighting suppliers. Launch priority: candidate after slice.

### 6. Implied adult venue: nightlife management

The user's original strip-club idea is retained under the confirmed implied-adult-content direction. Define its exact presentation before commissioning assets.

**Active loop proposal:** schedule acts → run sound/lighting → manage guest queues and service → de-escalate disruptions → settle an evening. Decisions: headliner versus capacity cost, safety staffing versus throughput, VIP exclusivity versus regular attendance, maintenance versus another show.

No explicit sexual interactions are assumed. Staff are adults with clear employment and safety boundaries. Business depth comes from operations and reputation; avoid turning exploitation into an unexamined optimal stat bonus.

Co-op: stage cues, service, door management, logistics. A guest does not need to participate in this venue to advance the shared campaign. Content settings may reduce incidental presentation but do not replace truthful store disclosures.

Connections: entertainer bookings, food supply, advertising, district nightlife. Launch priority: content and tone gate first.

### 7. Colosseum and lions: a distinctive spectacle requiring a design decision

Original idea: fighting lions in a colosseum. Open treatments include stylized animal combat or an obviously staged/animatronic arena. Recommended candidate: a corrupt spectacle operator using ridiculous robotic beasts; keeps the silhouette and encounter variety while strengthening the satire.

**Active loop:** select arena contract → read beast patterns and hazards → coordinate bait/position/objective roles → win or retreat → repair/recover. Decisions should differ from boxing: environmental control, arena objectives, multiple threats, and risk/reward escape routes.

Progression: survival contracts → crowd challenges → arena operation or engineering contacts. Defeat causes bounded loss and immediate alternatives. Co-op supports coordination without requiring all crew members; scale objectives and use NPC support.

Connections: industrial repairs, sponsorship, event concessions, robotics/controls relevant to the rocket. Launch priority: late; adds AI, animation, combat, and content-review cost.

### 8. Stock broker: research, allocation, and meaningful uncertainty

**Active loop:** inspect fictional company fundamentals/news → build a thesis → allocate limited capital → manage exposure → review outcomes. Avoid a guaranteed "buy before this quest, sell immediately after" infinite-profit loop.

Use a simulated market with explainable demand, events, delayed disclosures, and uncertainty. Distinguish trading profit from dividends and corporate ownership. Teach the interface through fictional reports rather than real brokerage instructions or real financial feeds.

Risk rules: no unlimited leverage; cap position size and borrowing; no negative balances from integer bugs; ordinary employment remains a recovery path after losses. Large player-controlled transactions should move quotes or be liquidity-limited.

Co-op: shared portfolio requires explicit permissions and expenditure thresholds; personal sandbox investments can use personal funds. All prices and fills are host-issued with quote expiry and market tick. Guests cannot submit a historical price or manipulate the host clock to earn profit.

Connections: industrial financing, sponsor relationships, strategic shareholding, market reactions to rocket tests. Launch priority: after economy foundations.

### 9. Gas-station attendant: service triage and fleet logistics

Latest user proposal makes this the starting location. Build one small, detailed first-person interior with working counter, readable job board, optional scratchers, and a free-to-start stock/cleanup task. Third-person exterior traversal and first-person interactions should share the same world and authority rules. Prototype the perspective transition here before expanding interiors.

**Scratchers:** proposed $1 tickets against a $5 starting bankroll. Purchase is a host-authorized money deduction plus one immutable ticket/outcome ID; scratching only reveals that existing outcome. Multiple scratching inputs never create multiple payouts. Interrupted reveals remain revealable, and settled tickets remain settled. Explain odds and offer instant reveal. Losing all cash leaves zero-cost work available. Example probabilities in ECONOMY.md are invented tuning values, not real lottery research.

Develop a full early progression loop with ticket families, collections, and strategic upgrades. Positive effective returns can be authored for this fictional progression system; the earlier $0.72-return example is not chosen balance. See [the opening design](OPENING_SCRATCHER.md).

**Active loop:** direct vehicles to pumps → select fuel/service → manage queues → restock shop → resolve breakdowns. Decisions: fast low-margin refuels versus longer profitable service; deliveries versus storage capacity; staffing peak traffic.

Progression: attendant → station manager → owner → fleet service network. Fictional fuels and simplified safety procedures suit the tone; a fuel minigame does not need real hazardous handling instruction.

Co-op: cashier, forecourt, service, delivery. Vehicle authority and interaction slots prevent two players moving the same vehicle or duplicating fuel inventory. Connections: delivery routes, industrial supply, airfield operations. Slice priority: the interior, scratcher, and free task only; the larger vehicle/fleet career follows later.

### 10. Marketing: creative allocation with measurable attribution

**Active loop:** interpret brief → identify audience → choose message/channel → spend budget → run a street event or campaign → inspect results. Decisions: cheap reach versus fit, immediate sales versus durable trust, provocative satire versus reputation risk.

Use fictional ad channels and authored creative choices, not scraped real personal data or a required live AI service. A campaign should reveal the causal chain between spend, audience, visits, and profit, with uncertainty and diminishing returns.

Progression: flyer hustler → local promoter → agency → citywide media group. Co-op: creative planning, street activation, data review, clients. Keep cooperative performance separate from a popularity contest between friends.

Connections: food demand, arena attendance, investor pitches, city reactions to the rocket. Potentially a shared support system before it becomes a full standalone career.

### 11. Pilot: transport skill and high-value contracts

**Active loop:** choose cargo/route → inspect weight and weather category → depart → navigate simplified hazards → land → settle cargo condition and punctuality. Decisions: payload versus handling, risky shortcut versus reliability, repair versus accepting another contract.

Start with readable arcade flight, not a flight-simulator feature promise. Progression from short-hop delivery to industrial charter and rocket test operations; realistic aviation procedures are not required.

Co-op: pilot, cargo handler, navigation/helper roles must all have meaningful interaction, with solo automation. Teammates can also stay in the city. Host checks cargo custody, route gates, flight state, landing, and reward. Networked aircraft, world scale, and collision cost make this an expensive late system.

Connections: logistics, remote suppliers, astronaut readiness, launch rehearsals. Launch priority: later, possibly a contained flight scene.

### 12. Fictional hustles and scams: negotiation puzzles with consequences

**Active loop:** identify an authored opportunity → learn an NPC's fictional priorities → commit a limited stake/prop → choose a pitch or bluff → respond to tells → resolve reward and consequences. Keep mechanics stylized; do not reproduce real phishing, identity theft, payment fraud, or scams against real players.

Depth: information gathering, risk, reputation, repeat-target suspicion, and alternate legitimate deals. The honest route should have unique advantages; the shady route carries legible heat and relationship costs. An automatic moralized punishment after every trick would flatten the choice, but unbounded fraud profit would flatten the economy too.

Co-op: coordinated NPC distractions and pitch roles, with consent around shared spending. No mechanics for taking a friend's bank balance without permission. Connections: street encounters, sponsors, reputation and inspection. Launch priority: one contained encounter after the core loop works.

## Business ownership and passive simulation

Common data: business ID/type, owner crew, location, capacity, equipment choices, staff assignments and wages, inventory, operating schedule, prices/menu, demand, reputation, wear, liabilities, pending contracts, cash flow, and last authoritative simulation tick.

Net profit must be explainable: revenue minus materials, wages, rent, utilities, waste, maintenance, and configured taxes/fees. Add only costs that create choices; excessive recurring drains can make ownership feel like punishment.

Staff need a small set of legible strengths: service, throughput, reliability, and a preference/constraint that affects assignment. Do not promise a full individual life simulator. Managers automate routine decisions; they do not remove all strategic tradeoffs.

Remote businesses use aggregate simulation. Nearby businesses provide physical feedback derived from the same state. Do not calculate an income stream twice because multiple players are standing nearby. No offline real-time accrual is proposed for the first release; this is still passive income during an active crew session.

## Character, needs, and progression

Proposed skills: operations, persuasion, combat, performance, finance, engineering, and piloting. Unlock tactical options and contacts, not only percentage boosts. Avoid requiring the same player to grind every career.

Use light stamina and injury consequences with bounded recovery. Hunger/sleep/cleanliness are optional design questions, not automatic survival-game requirements. Busywork that forces everyone to leave their chosen activity together harms co-op.

Character appearance and personal discretionary cash support identity. Essential crew infrastructure must not depend on a departing guest taking a unique quest item away. Guest progress is stored per crew in the host world initially; cross-world economic progression is not assumed.

## Reputation, attention, and city consequences

Separate local relationships, brand trust, and regulatory attention. One universal good/evil meter cannot express a beloved entertainer with a chaotic business reputation.

Proposed consequence loop: risky action → witnessed/recorded event → understandable warning/inspection → choice to repair, contest, comply, or accept a bounded penalty. Cooldowns and a recovery route stop a cascade from permanently locking the campaign. City consequences should belong to the actors and affected businesses where possible; don't unexpectedly punish an uninvolved guest's personal account.

Police chases, prison simulation, and complex criminal AI are not baseline requirements. Those would be separate systems with substantial co-op and production cost.

## Rocket program and shared contracts

The late game is a rocket-ship tycoon phase, not only a final launch minigame. Its production system includes blueprint tiers, research evidence, bays/tooling, component inventories, qualified staff, quality tests, delivery contracts, launch windows, repairs, and cash reserves. Choose a deliberately small initial part vocabulary (engine, tank, airframe, avionics, payload/crew module) with compatibility rules rather than a fully realistic engineering simulator.

Typical management decision: a lucrative cargo contract uses the same assembly bay and engine stock as the Mars vehicle. Accepting it improves cash flow but delays research; a second bay costs money and needs staff. A quality-control upgrade reduces expected rework but consumes power/capacity. These are strategic tradeoffs, not merely higher numbers.

Separate inventory states: ordered → delivered → reserved → assembled → tested → installed → consumed/recovered. Reserve parts and funds atomically. A client cannot install a component twice or complete the same delivery contract again after a reconnect.

Co-op can assign procurement, factory operations, test flight, and contracts, with NPC automation where necessary. Host-owned production progresses on a fixed world clock while players visit separate interiors. Show production bottlenecks and estimated completion at a board or dashboard; avoid demanding that every player repeatedly press a console.

Suggested stages: secure lot and charter → subscale demonstration → engine/tank tests → airframe assembly → life support and crew module → orbital trial/rehearsal → final launch → Mars arrival.

Each stage has a funding allocation, supplies, technical evidence, and a visible world change. A failed engineering test consumes a bounded test budget and reveals a concrete issue; it should not randomly delete trillions of earned progress. Offer paid specialist contracts and alternative supply routes so a player who dislikes piloting or fighting still has a campaign path.

Co-op finale roles can include launch director, systems operator, pilot, and logistics officer, with NPC assistance and difficulty scaling. All launch prerequisites are host-checked. The crew confirms an irreversible launch step; an individual guest cannot end everyone's campaign by touching a console.

## Co-op social contract

- Shared venture funds plus personal allowances; default business purchases use the venture account.
- Roles: owner/admin, trusted operator, member; UI explains exactly what each can do.
- Configurable large-purchase approval and a visible ledger; no routine pop-up voting for every ingredient.
- Reserve items and money when an action starts; settle or refund when it ends. Show reservations so others understand an unavailable balance.
- Join-in-progress sends a consistent snapshot and subsequent ordered state updates. Rejoin binds to an authenticated identity, not a user-supplied display name.
- If a guest leaves, host resolves their run by explicit activity policy. If host leaves, save and return to menu; host migration is not assumed for version one.
- Global pause requires crew agreement or owner control; a minigame menu must not pause everyone else's world.
- Pings, quick messages, remappable controls, and text readability are core usability. Voice chat is a separate privacy/moderation/dependency decision.

## What depth still requires

The catalogue establishes directions and connections. Each chosen activity still needs a playable prototype, exact controls and state transitions, failure tables, animation/asset lists, economy tuning, authored encounter content, accessibility tests, and observed co-op fun. Do not tell future collaborators that "all systems are designed" because this notebook exists.
