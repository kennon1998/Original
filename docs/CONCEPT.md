# Working concept: a city that builds your escape

Status: design proposals unless marked confirmed. Read ORIGINAL_PROMPT.md and DECISIONS.md first.

## Pitch

You and your crew start broke in a ridiculous city where every building offers a way to make money. Work shifts, run scams inside fictional game rules, fight for prize money, build businesses, manipulate your public image, and turn a street-level hustle into an industrial empire. Together, construct an increasingly absurd rocket in the city skyline and fund a few-trillion-dollar mission to Mars.

The emotional arc is **"we worked that corner" → "we own that block" → "our rocket is taller than this city."**

Confirmed direction: stylized 3D, third-person city traversal, detailed first-person interiors/selected areas, essential co-op, adult satire with implied adult content, and a late-game rocket-ship tycoon. Proposed: private 2–4-player crews, a persistent host-owned city, and a campaign that can also run with one player.

## What could make it ours

City business games, social minigame worlds, and incremental economies already exist. The premise alone is not proof of originality. Our distinctive combination should be demonstrated through play:

1. **Visible escape project.** The rocket site exists from the opening minutes. Every major investment changes something physical: foundations, engine rigs, tanks, crew modules, launch tower.
2. **Earn expertise, then buy leverage.** Personally doing a job teaches its operational puzzle. Ownership preserves that puzzle at a management scale rather than replacing it with a single "income +10%" button.
3. **Co-op specialization without forced waiting.** A cook, fighter, promoter, and pilot can pursue different activities, yet solve shared contracts and funding problems together. Solo-capable tasks remain useful when friends leave.
4. **Your empire bends the city.** Sponsored boxing brings customers to food stands; grocery logistics feeds venue concessions; a publicity stunt moves demand and attracts inspection. City systems produce stories.
5. **Numbers change what you do.** Street earnings lead to equipment and hiring; ownership leads to supply chains; large contracts lead to research and aerospace capacity. Trillion-dollar progress comes from new capabilities, not repeating a starter shift billions of times.

## Design pillars and tradeoffs

| Pillar | What players should feel | Design implication |
| --- | --- | --- |
| Playful physical city | "I know this street and who works here" | Dense landmarks, short routes, visible interiors, readable third-person interactions |
| Depth through decisions | "A better plan changed the outcome" | Tradeoffs, feedback, recovery, mastery; avoid accumulating meters without choices |
| Shared ambition | "Everyone helped build this" | Shared goals and contribution history; personal identity and discretionary cash |
| Comic upward mobility | "Our taco stand somehow funded an engine" | Broad satire, fictional corporations, escalating business absurdity |
| Fair persistence | "Our work is safe" | Reliable saves, clear permissions, no punishment for being away |

The city is not required to simulate every citizen at full detail. Simulate what creates decisions; use cheaper background models elsewhere. Depth is also not synonymous with realism: fuel chemistry and tax filing would only belong if they create enjoyable decisions.

## Proposed career progression

The latest review recommends seven overlapping chapters: **last $5 → neighborhood hustles → skilled operator → business owner → network operator → industrial company → space company**. Players specialize through branches such as food, repair/manufacturing, logistics, fight/entertainment, finance, or aviation. Tools, competence, contacts, contracts, and capacity unlock larger opportunities; a player does not need to complete every job.

Logistics, repair, fabrication, utilities, and construction provide the bridge from city businesses to aerospace. At larger scales, the visible city becomes headquarters for outside customers and regional/national networks. This gives large revenue a source beyond the same small crowd of local NPCs. See [CITY_PROGRESSION.md](CITY_PROGRESSION.md) for job ideas, detailed ladders, and proposed income bands.

## Latest user idea: $5, a gas station, and a change of perspective

The player's first usable money could be just $5. From a third-person street view, enter a gas station and switch into a much more detailed first-person space: scratched counter, buzzing refrigerator, readable till, snack shelves, tired clerk, lottery display, and flyers advertising work. Choose whether to buy a scratcher, take a free-to-start shift, or leave for another opportunity. The same station can later become the crew's first property or fleet-service hub.

Scratchers are optional fictional-currency interactions. Reveal the ticket physically with a cursor/controller, with a one-press reveal alternative. Determine and commit the outcome when it is bought; reconnecting, re-entering, or reloading cannot produce a fresh ticket result. Odds and prizes are authored and disclosed through an understandable payout table. No purchase of game currency, cash-out, peer trading, or required jackpot route is proposed.

Expand the scratcher concept into a substantial progression activity, with original ticket families, strategic upgrade choices, collection milestones, and a transition into ownership. See [the focused opening design](OPENING_SCRATCHER.md); its specific mechanics are proposals. The earlier negative-return lottery example does not constrain the final design: fictional progression bonuses can deliberately make this a viable early career.

If the player spends all $5 and loses, a zero-cost stocking, cleanup, or delivery task remains available. Do not require a ticket win to begin the campaign. Whether each starting character or the whole crew begins with $5 is still open.

First-person detail is concentrated around meaningful interaction spaces, not every drawer in the city. Keep consistent stylized art direction while increasing close-range detail. Set camera FOV, head bob, sensitivity, transition, and motion options; do not force a disorienting swoop. Use short player-local transitions and an authoritative interior/area ID. A teammate can remain outside or work elsewhere without a global scene change.

## A proposed opening evening

1. Start outside the gas station with a proposed $5. Enter its detailed first-person interior, inspect a scratcher or a job flyer, and discover a free-to-start route to earnings. A visible launch lot and a battered model rocket introduce the impossible goal.
2. Each player can choose a short introductory job. A street-food stand teaches preparation and demand; the grocery teaches stock and routes; the gym teaches timing and stamina.
3. A city event creates a shared contract: serve a rookie fight night. One player cooks, another runs supplies, another promotes or fights. Each role is optional; NPC substitutes keep small crews viable.
4. Profits buy the first license or equipment improvement. A transparent ledger shows wages, material costs, profit, and the contribution to the shared venture.
5. The group buys a first stand and hires an attendant. It generates modest session-time income while they explore. Quality and shortages remain legible.
6. The crew funds a tiny propulsion demonstration at the launch lot. A visible test, comic failure risk with bounded recovery, and a new industrial contact reveal the next chapter.

Pacing is a hypothesis. Test whether a newcomer can explain the goal and make a meaningful choice within the first 10–15 minutes; do not commit an untested cutscene-heavy opening.

## City structure

Start with a compact district and expand when activities justify more streets. Proposed eventual districts:

| District | Identity and buildings | Economic role | Rocket connection |
| --- | --- | --- | --- |
| Market Ward | Food carts, grocery, gas station, cheap homes | Wages, stock, local demand, first ownership | Logistics contacts and first seed money |
| Show Mile | Gym, boxing club, arena, entertainers, implied adult venue, casino | Spectacle, sponsorship, reputation, discretionary spending | Publicity, investor access, crew morale |
| Exchange Quarter | Broker, marketing studio, offices | Capital, contracts, risk, corporate competition | Large financing and procurement |
| Foundry Belt | Warehouses, workshops, industrial suppliers | Manufacturing, throughput, energy, maintenance | Airframe, engines, tanks, quality testing |
| Airfield / Launch Edge | Flight school, cargo apron, assembly and launch lot | High-value deliveries, engineering trials | Flight skill, launch readiness, the finale |

Not all buildings need unique minigames. Separate full activity locations, supporting services, mission interiors, and background facades. The map must make that distinction clear so doors do not promise nonexistent content.

Travel should create route choices and encounters, not bury sessions in commuting. Begin with walking/sprinting and a readable map; add vehicles only after pedestrian city play and networked collision are solid. A taxi or transit interaction is a cheaper alternative to an early fully simulated driving game. Loading into an interior must not force everyone else to leave their activity.

## Active, managed, and passive play

- **Active:** direct skill play: cook an order, dodge a punch, unload a delivery, perform a routine, land a plane.
- **Managed:** assign staff, set a menu, schedule a fight, buy inventory, price stock, plan contracts.
- **Passive:** the saved business rules generate bounded profit while the crew's world runs. Staff competence, inventory, maintenance, and demand explain the result.

Active intervention should improve a business or resolve a problem, but ownership must not force the owner to redo every shift. Let players inspect the drivers of profit and choose when to intervene. Business automation is earned relief, not a subscription to chores.

## Tone and narrative

The target is adults laughing at exaggerated ambition, precarious work, influencer culture, and corporate double-speak. The city should have characters worth caring about, not only targets to exploit. Ethical and shady routes both need interesting play. "Scam" mechanics should be fictional, bounded encounter puzzles with consequences, not tutorials for actual fraud.

Use original companies and public figures. An original rival founder can evoke the space-billionaire archetype through invented behavior and a different identity. Do not assume permission for a real person's likeness, voice, trademark, vehicle designs, or implied endorsement.

Adult venues can use non-explicit stage silhouettes, implied backstage spaces, door management, staffing, sound checks, and business decisions. Adults-only tone does not require explicit imagery. Record the chosen treatment for store disclosures and asset production.

Animal arena combat is in the user's original vision. Keep it on the idea list; evaluate its gameplay, tone, and content implications before production. A staged animatronic lion arena is one proposed interpretation, not a confirmed replacement.

## Late game: rocket-ship tycoon

The latest user direction makes aerospace management a major playable phase. Business profits become working capital for engineering teams, assembly lines, launch facilities, testing, contract bids, and supplier deals. The management loop is **choose contracts and research → procure parts → allocate facilities/staff → build and test → resolve bottlenecks → launch → reinvest toward Mars**.

Distinguish bespoke project work from repeatable commercial operations. Early test rockets prove technology; later satellite/cargo contracts can fund the Mars program. A growing assembly floor and launch site provide physical first-person spaces as well as management dashboards. This is an intentionally simplified fictional aerospace economy; illustrative trillion-dollar costs are game tuning, not estimates of a real Mars program.

Keep the city useful: grocery and catering feed workers, marketing brings contracts, logistics moves components, industrial ownership supplies materials, and flight experience supports trials. Players who prefer street work can delegate aerospace tasks to specialists; players who love management can automate earlier shifts. Co-op partners can inspect a factory, negotiate a contract, and fly a trial concurrently.

## Endgame

The rocket is a staged cooperative project, not a button unlocked by a bank balance. Financing, supplier capacity, engineering evidence, crew readiness, and publicity all contribute. Cash buys resources but cannot skip every requirement. At least two routes should exist for major non-cash prerequisites so no particular minigame is mandatory for the entire campaign.

Recommended initial finish: a playable launch sequence and a compact Mars arrival/epilogue. A fully simulated Mars colony is a separate production decision. Completing the campaign should allow city free play from a pre-launch checkpoint; do not destroy players' businesses or overwrite the only save for a joke ending.

## First playable and vertical slice

**Technical proof:** two remote players can connect, move independently, complete a small authoritative delivery, receive one payout, disconnect/rejoin, and restore the same world. Use gray boxes and placeholder art.

**Vertical slice:** one dense block, a detailed first-person gas station with the proposed $5 opening, a zero-cost stock/delivery task, a street-food shift, one ownable food business, and the first small rocket test/management board. Grocery is initially a small supplier interaction; rookie boxing is the next playable expansion rather than a prerequisite for this slice. The added camera/interior work makes it important to avoid building every candidate activity at once.

Required evidence before expanding:

- Two players, then the proposed maximum crew, can split across activities without desync or global loading interruption.
- The opening and food activity offer different decisions, readable failure/recovery, and room for mastery. When boxing is added in the next expansion, verify its combat loop and network behavior separately.
- Grocery logistics changes the food business's outcome in a way a player can explain.
- Shared money and permissions do not create accidental griefing.
- Reloading or reconnecting neither loses an earned payout nor creates a duplicate.
- The rocket milestone visibly reflects the crew's investment.
- Playtesters understand the overall promise without reading this document.

## Working titles

Uncleared brainstorming labels: **Hustle to Orbit**, **Broke to Mars**, **Exit Capital**, **One-Way City**. "Hustle to Orbit" is a useful temporary pitch label. None has trademark, store-name, or domain clearance; keep the repository name unchanged for now.
