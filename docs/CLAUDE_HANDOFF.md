# Game development brief: a co-op city hustle that becomes a rocket empire

This is the user's game concept and its current working design. Help develop it through brainstorming, specifications, prototypes, production, security validation, and eventual Steam release. Treat the user's requirements as authoritative and identify additional suggestions as proposals. This document is self-contained.

## Core vision

Start small in a stylized city, with a small player character and a proposed $5 in your pocket. Enter a gas station, buy fictional scratch tickets, work, take risks, unlock opportunities, and build your first source of income. Explore many buildings offering distinct activities. Turn wages and winnings into ownership, staffed businesses, investments, industrial production, and eventually a few-trillion-dollar space program.

The late game becomes a substantial rocket-ship tycoon. Manage facilities, engineering teams, component supply, assembly, testing, contracts, and launch operations, culminating in a mission to Mars. The growing rocket and launch site should visibly change the city's skyline.

The emotional arc: we worked this corner, then we owned this block, and now our rocket towers above the city.

## User requirements

- Stylized 3D world, with third-person city traversal.
- Enterable buildings and selected areas become much more detailed first-person environments.
- Co-op is essential from early prototyping.
- Adult satire with implied adult content.
- A wide variety of active activities and passive businesses.
- Deep systems with meaningful decisions, progression, consequences, recovery, and connections to the rest of the game.
- A few trillion dollars is the intended eventual scale.
- A playable rocket-ship tycoon phase leads to Mars.
- Maintain a living design record as decisions evolve.
- Develop toward a secure, Steam-publishable release, with honest validation of what actually works.

## Opening: a complete gas-station progression activity

Proposed starting scene: third-person view outside a gas station with $5. Enter and switch to a detailed first-person interior: worn counter, clerk, refrigerators, shelves, ticket display, job board, and a small table for revealing tickets. This place can later become a job, a property, and a logistics supplier for the space company.

The scratcher activity should have enough progression to stand as a meaningful early career. Proposed loop:

1. Inspect a ticket's price, published rules, payout possibilities, and collection rewards.
2. Buy it and reveal the result using tactile scratching or an accessible instant-reveal option.
3. Receive the committed outcome once, including cash and any collection progress.
4. Choose between another ticket, an upgrade, saving toward ownership, or taking a nearby job.
5. Unlock different ticket families, useful station relationships, and new strategic choices.
6. Invest some earnings in a lasting business and expand into the city at the player's pace.

The strategy comes from ticket selection, bankroll allocation, upgrades, collections, and deciding when to invest elsewhere. Scratching speed or cursor technique should not secretly change the odds. Convenience settings must not penalize rewards.

Proposed ticket families: a simple low-stake matching ticket, a neighborhood-symbol collection ticket, and a higher-variance launch-themed ticket. These rules, names, visuals, and reward tables still need to be designed. Do not assume a pictured rocket part becomes a usable industrial component without an explicit rule.

Upgrade candidates include clearer collection tracking, different ticket families, a choice of collection goals, and clearly described bonuses to future-ticket payouts or probabilities. Essential accessibility options are free. A purchased ticket retains its issued rules; upgrades do not retroactively reroll it.

This is a fictional progression economy. Its ticket career may intentionally become profitable through upgrades or bonuses. No final odds, payout curve, or upgrade tree has been selected. Model the distribution of bankroll outcomes and time to unlocks, not only expected return.

A zero-cost stocking, cleanup, or delivery job remains available if all $5 is lost. No jackpot is required to access the city or finish the campaign. No purchasable wager currency, cash-out, or player-to-player betting is proposed.

## Perspective and environment design

The third-person city provides orientation, routes, landmarks, and a sense of scale. First-person interiors provide close-up interaction and detail where the player actually works or plays. Concentrate detail around meaningful spaces and objects; every background building does not need a full bespoke interior.

A perspective/door transition is local to that player. It must not globally unload another player's activity. Use a persistent character identity and world-zone IDs; avoid duplicate character bodies or inventory when changing views. Other players should see a coherent full-body character while the local player sees first-person hands as appropriate.

Support FOV and sensitivity controls, motion/head-bob options, remapping, controller input, readable text, captions, and a low-motion transition. Close-range detail should retain the same stylized visual identity as the exterior.

## Activity and building catalogue

Preserve these user-requested directions. Initial depth proposals:

| Activity | Active decisions | Management/progression | Connection to the shared economy |
| --- | --- | --- | --- |
| Gas station and scratchers | Ticket strategy, service queues, stocking, recovery work | Upgrades, station ownership, staff, fleet services | First income, suppliers, logistics |
| Street-food vendor | Menu, prep, cooking, throughput, waste | Cart to staffed kitchen to catering network | Grocery inputs, event concessions, workforce catering |
| Grocery | Shelf priorities, checkout, substitutions, reorder timing | Store ownership and wholesale distribution | Supplies food and other businesses |
| Rookie boxing/fights | Spacing, guard, stamina, tells, risk | Training, fights, gym/venue management | Prize money, publicity, sponsors, concessions |
| Entertainer | Routine choice, timing, audience reading | Bookings, equipment, venue ownership | Events, demand, fundraising |
| Implied adult venue | Stage cues, guest flow, service, safety staffing | Scheduling, staff, reputation, maintenance | Nightlife, entertainment and supplier contracts |
| Casino | Published risk, stake selection, game-specific decisions | Events and venue operations | Optional earned-currency activity and social destination |
| Colosseum/lion arena | Read patterns, positioning, hazards, retreat | Arena contracts, spectacle, repairs | Sponsorship and engineering contacts |
| Stock broker | Analyze fictional information, allocate capital, manage exposure | Investments and strategic holdings | Finance and industrial opportunities |
| Marketing | Audience fit, channel, message, spending, attribution | Agency and media network | Demand, contracts, sponsorship and launch publicity |
| Pilot | Payload, route, handling, landing, cargo condition | Flight contracts and fleet/test operations | High-value logistics and aerospace trials |
| Fictional hustles/scams | Authored NPC negotiation, bluffing, information, risk | Contacts, reputation, consequences | Alternative opportunities and relationships |

Keep adult-venue presentation within implied content. Exact animal-combat treatment remains open; stylized combat and an animatronic spectacle are options. Marketing and piloting are currently treated as separate careers. Fictional scams are bounded NPC game puzzles, not real-world fraud instructions or ways to take another player's money without permission.

Each activity needs a short understandable loop, meaningful choices, feedback, partial success/failure, a recovery route, skill progression, co-op roles, host-validated outcomes, persistent state, accessibility, and tuning variables. Do not implement everything at once.

## Proposed natural progression and additional careers

The user wants a natural order of city progression with scaling income. Recommended chapters are **last $5 → neighborhood hustles → skilled operator → business owner → network operator → industrial company → space company**. These overlap and support several specializations. A player can develop through food, entertainment, repairs, logistics, business, or aviation without personally completing every career.

| Chapter | Example activities and opportunities | Proposed net crew income per real minute |
| --- | --- | ---: |
| Last $5 | Scratchers, free stocking/cleanup, help with a delivery, returnable cans | $5–$25 |
| Neighborhood hustles | Food/parcel delivery, food-cart assistance, washing cars, busking, scrap collection, small resale | $25–$250 |
| Skilled operator | Boxing, mechanic/repair work, catering, event sound/lighting, marketing, fabrication | $250–$2,500 |
| Business owner | Staffed shop, food stand/diner, garage, laundromat, grocery, gym, venue, agency | $2,500–$50,000 |
| Network operator | Distribution, regional fleets, venue/catering chains, maintenance or construction crews | $50,000–$5 million |
| Industrial company | Component manufacturing, materials, automation, power, heavy logistics, engineering tests | $5 million–$500 million |
| Space company | Commercial launches, orbital freight, reusable fleets, component contracts, Mars program | $500 million–$5 billion |

All rates are invented tuning proposals: whole-crew net income averaged over full cycles, after costs, not individual wages or guaranteed returns. They are not multiplied automatically by the number of connected players. Multiple profitable operations may contribute. They do not imply a final campaign length or instant earnings when buying a building. Losses and lower-performing operations remain possible.

New job candidates with a clear bridge into later play:

- Repair/resale: diagnose discarded goods, select repairs, resell; expand into a refurbishment company and eventually electronics/avionics production.
- Courier/logistics: plan deliveries and protect cargo; grow from bicycle to van to warehouse to aerospace component transport.
- Car detailing: choose treatments and manage limited bays; grow into staffed sites and fleet-service contracts.
- Fabrication: interpret simplified blueprints, align parts and inspect quality; expand from a machine shop to rocket component production.
- Sound/lighting: coordinate cues and handle equipment problems; build an event-production and broadcast company.
- Warehouse work: organize stock and loading routes; grow into distribution and heavy-component logistics.
- Utilities: solve abstract power/cooling and maintenance puzzles; supply commercial buildings, factories, and launch facilities.
- Construction: sequence deliveries, equipment, and crews; grow from renovations into factories and launch-site construction.

Preserve branching career ladders. For example, stocker → courier → warehouse owner → logistics company → aerospace delivery; or rookie boxer → sponsored fighter → gym/promoter → venue/sponsorship company → fund the space program. Every route can hire or contract specialists outside the player's chosen skill set.

Small tools, stock, a cart, a bench, or a service van can be owned early. Buying an entire property is a later step. Unlock larger work through relevant equipment, demonstrated competence, contacts, and capacity, with alternative paths through hired specialists. Avoid requiring the player to master unrelated jobs to advance.

Income should grow through capability and scale: skill, equipment, ownership, employees, coordination, outside customers, and higher-value production. Large companies sell beyond the visible city, with headquarters and logistics represented locally. The same starter job does not suddenly pay millions because the player is wealthy. Advanced active work can instead solve a more valuable problem or complete a larger contract.

An illustrative $2,500 cart earns $800 revenue per five-minute cycle and spends $300 on ingredients, $100 on overhead, and $200 on a worker: staffed profit $200/cycle ($40/minute). Operating it personally replaces the worker and adds $40/minute. Once another activity pays more, hiring becomes sensible. This is an early microbusiness example, not the later property/portfolio earning band.

An illustrative commercial launch earns $200B revenue and costs $170B across a ten-minute effective cycle, leaving $30B net ($3B/minute). Reaching $3T only through such orders requires 100 completed contracts. Earned staff/production automation should handle routine orders while players tackle research, novel missions, and management decisions. Capacity, working capital, demand, and actual costs prevent unlimited free scaling. These are fictional balance examples, not real aerospace estimates.

Keep the first slice compact. Additional careers are a prioritization menu, not a requirement to implement every system before testing the opening.

## Ownership, automation, and city consequences

Personally doing work teaches a business's operational puzzle. Ownership then changes the level of decision-making: staff, equipment, prices, inventory, capacity, demand, upkeep, and contracts. Passive operation should create understandable results while the crew plays elsewhere.

Show profit drivers rather than only an unexplained income number. Active intervention can improve operations or handle a challenge, but owning ten businesses must not require manually repeating ten shifts each day.

Connect activities: fight nights need concessions and marketing; food stands need wholesale supply; vehicle fleets need fuel/service; factories need logistics and workers; the rocket program needs industrial capacity and funding. Use demand limits and bottlenecks so one universal multiplier does not solve everything.

Separate relationships, brand trust, and regulatory attention. Consequences should be understandable and recoverable. Ordinary low-risk work remains an alternative after a failed risk or investment.

## Co-op working model

Proposed initial target: private 2–4-player crews, with one host-owned persistent world. The exact player count is not yet approved. Support solo play through the same simulation if feasible.

Use a shared venture account plus personal discretionary accounts. Define roles and purchasing permissions. Large shared commitments need an explicit crew policy; avoid disruptive voting on every routine item.

Players can split across different buildings and activities. Collaboration should improve coordination or capacity without requiring every friend to wait through the same minigame. Provide useful solo/NPC fallbacks for necessary tasks. A spectator or helper does not accidentally create a duplicate reward.

The host owns campaign progress. Guest reconnect returns to saved player-in-world state. Initial host exit saves safely where possible and ends the session; seamless host migration and an always-running shared world are not assumed. Cross-world transfer of currency or inventory is not proposed.

Whether the initial $5 is per character or per crew remains open. Starter grants must not repeat when a guest rejoins or recreates a character.

## Economy and rocket tycoon

The game must change how money is earned as scale grows: work and ticket progression, staffed businesses, networks, industrial contracts, then aerospace operations. A $3T goal at a constant net $1M per minute would take 50,000 hours, so early loops cannot remain the primary funding engine forever.

Separate revenue, profit, available cash, reserved cash, debt, enterprise valuation, stock holdings, and actual program funding. Valuation is not spendable cash. Count committed rocket funding once; do not double-count a factory and the parts it produces.

Proposed program stages: secure the lot, demonstrate a small rocket, test engines and tanks, build facilities/airframes, prove crew systems, perform rehearsals/trials, launch, arrive on Mars. Cash, capacity, supplier access, technical evidence, and crew readiness all matter. Multiple routes should exist for major requirements so one disliked minigame cannot block the campaign.

The late-game management loop is choose contracts/research, procure components, assign facilities and staff, build, test, solve bottlenecks, launch, and reinvest. A commercial contract may compete with the Mars vehicle for an assembly bay or scarce engine, creating a real tradeoff between income and schedule. Failure should consume a visible test budget and reveal an issue, rather than randomly erase trillions of progress.

Proposed initial component vocabulary: engine, tank, airframe, avionics, payload/crew module. This is a deliberately simplified fictional tycoon, not a promise of realistic aerospace simulation. Funding figures are game balance, not real Mars mission estimates.

Passive income/production is proposed to run while the host world is active; real-world offline accrual is not assumed. Mars scope is open; a launch and compact arrival/epilogue is the initial scope recommendation.

## Technology and security requirements

No engine is approved yet. Evaluate a supported stable engine and prove the actual Steam transport, Windows export, independent interiors, and persistence before committing to large content production.

The host validates gameplay-critical actions and computes rewards. Guests submit intentions, not balances, successful outcomes, arbitrary scene paths, or payout amounts. Check authenticated identity, permissions, proximity, state, quantities, resource availability, timing, and rate limits.

Ticket outcomes commit at purchase and settle once. Reconnect, reload, repeated reveal input, or duplicate network requests cannot reroll or repay a ticket. Apply the same durable idempotent transaction model to jobs, contracts, inventory, and rocket parts. Reliable network delivery is not a substitute for recovery logic.

Use checked integer money, explicit bounds/rounding, inventory and cash reservations, a ledger, versioned data-only saves, stable allowlisted content IDs, safe parsing limits, rotating backups, and migration on copies. Do not deserialize executable objects or load arbitrary resources from peers/imported saves. Steam Cloud, if added, requires a conflict design; it is not an always-online shared database.

A player-host can alter their own process/save; this model does not promise tamper-proof fairness against the host. Transport encryption does not validate game actions. Keep publisher credentials and signing secrets outside client builds and source. Pin and track dependencies, licenses, and asset rights, and test affected behavior after updates.

## First development gates

1. Specify the gas-station layout, camera transition, one ticket family, one meaningful upgrade/collection choice, zero-cash recovery task, and the exit into the city.
2. Build a gray-box technical proof: two remote players, independent perspectives/zones, one job or ticket transaction, one correct reward, save, disconnect, rejoin, and packaged Windows execution.
3. Create a small vertical slice: one street block, detailed gas station, scratcher progression sample, food activity, one staffed business, a small supplier dependency, and a first rocket demonstration/management board.
4. Observe player comprehension, decisions, recovery, useful co-op contribution, and desire to continue. Model bankroll variance and crew-size progression; do not call a static earnings table validated balance.
5. Expand content only after the slice demonstrates the game's identity and repeatable production workflow. Rookie boxing is a proposed next activity; preserve the rest of the catalogue for prioritization.
6. Build toward alpha, beta, and release with explicit save-integrity, network, performance, accessibility, rights, security, and current Steam review/content gates.

## Steam and production boundaries

The target is an eventual Steam release. Current policies, partner onboarding, fees/timing, content surveys, ratings, applicable AI disclosures, networking entitlements, and review requirements need live verification. No Steam approval or publication readiness is claimed.

Use fictional brands and characters. Track rights/provenance for all code, plugins, models, textures, fonts, animations, audio, and marketing assets. Store copy must truthfully describe the implemented player count, host-world behavior, mature themes, and hardware/platform support.

Team size, budget, schedule, final engine/title, price, exact launch activity list, and final campaign length remain open. Estimate production only after a working slice provides evidence. No engine project, game networking, or production security implementation exists in the current repository; only design/research material and a small economy worksheet have been created so far.

## First task for Claude

Develop the opening gas station into a precise playable specification: layout, first-person interactions, ticket purchase/reveal/settlement states, upgrade choice, collection milestone, zero-cost recovery job, co-op permissions, disconnect/reload behavior, and a clear route toward first ownership. Mark new suggestions as proposals. Keep the broader city-to-rocket-tycoon arc intact. Implement a bounded prototype only after engine/toolchain selection and technical validation are addressed.
