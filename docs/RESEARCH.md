# Research dossier and evidence limits

Research date: 2026-11-01, America/Indianapolis. Purpose: develop the concept and identify production, security, and publishing constraints. This is a first research pass, not completed market validation or verified release clearance.

## What was actually researched

Eleven public primary-source files were fetched over verified HTTPS using the environment's configured proxy and inspected locally: Godot license and development documentation, Valve networking documentation, and OWASP guidance. The [retrieval manifest](research/source_manifest.json) records exact URLs, HTTP results, response sizes, and SHA-256 hashes. It identifies the fetched bytes; it does not pin the upstream branches or independently certify their contents.

Steamworks, Steam store pages, and the hosted Godot documentation were denied by the proxy (`Tunnel connection failed: 403 Forbidden`). No search/browser connector is available in this session. We did not bypass that policy or treat an inaccessible page as read. Official Godot source documentation on its separately accessible GitHub repository was read directly; that is its primary documentation source, not a proxy fetch of the denied site.

The environment draft now contains custom research domains `partner.steamgames.com`, `store.steampowered.com`, and `docs.godotengine.org`, preserving the existing package-manager preset. Save was confirmed, but the change is not applied or published by a draft update. To enable the blocked research, review/save these settings and publish the environment through the environment UI. Then retry the actual pages before calling them verified.

## Source register: retrieved and inspected

| ID | Primary source | What it supports | Limitation |
| --- | --- | --- | --- |
| R01 | [Godot engine MIT license](https://raw.githubusercontent.com/godotengine/godot/master/LICENSE.txt) | Commercial use permission and notice requirement | License for this project, not every asset/plugin |
| R02 | [Godot license compliance guide](https://raw.githubusercontent.com/godotengine/godot-docs/master/about/complying_with_licenses.rst) | Games can use their own license; engine and third-party notices still matter | Guidance is not individual legal review |
| R03 | [Godot high-level multiplayer](https://raw.githubusercontent.com/godotengine/godot-docs/master/tutorials/networking/high_level_multiplayer.rst) | Peer abstraction, ENet, RPC authority, sender IDs, reliability/channels, host validation | Examples are teaching material, not a secure finished game or Steam adapter |
| R04 | [Godot saving games](https://raw.githubusercontent.com/godotengine/godot-docs/master/tutorials/io/saving_games.rst) | Persistent objects, JSON/binary tradeoffs, custom state-loading work | Does not solve durable transactions, schema migration, adversarial inputs, or Cloud conflicts |
| R05 | [Godot thread-safe APIs](https://raw.githubusercontent.com/godotengine/godot-docs/master/tutorials/performance/thread_safe_apis.rst) | Active scene tree is not thread-safe; loading/resources need coordination | Specific behavior depends on chosen stable engine version |
| R06 | [Godot Windows export](https://raw.githubusercontent.com/godotengine/godot-docs/master/tutorials/export/exporting_for_windows.rst) | Release export workflow, architecture selection, optional code-signing setup | Exporting is not equivalent to a tested Steam release |
| R07 | [Valve GameNetworkingSockets README](https://raw.githubusercontent.com/ValveSoftware/GameNetworkingSockets/master/README.md) | Reliable/unreliable messages, encryption, lanes, test impairment tools, distinction from Steam-only services | Does not provide entity replication, game authorization, or automatic Steam relay entitlement |
| R08 | [Valve networking security policy](https://raw.githubusercontent.com/ValveSoftware/GameNetworkingSockets/master/SECURITY.md) | Upstream vulnerability reporting route | Not a security assessment of our future integration |
| R09 | [OWASP input validation](https://raw.githubusercontent.com/OWASP/CheatSheetSeries/master/cheatsheets/Input_Validation_Cheat_Sheet.md) | Syntax plus semantic checks, allowlists, limits before parsing, separate authorization | General software guidance adapted here to game commands |
| R10 | [OWASP deserialization](https://raw.githubusercontent.com/OWASP/CheatSheetSeries/master/cheatsheets/Deserialization_Cheat_Sheet.md) | Risks of untrusted native object reconstruction; data-only parsing principles | Not a Godot-specific audit or guarantee that any JSON is safe |
| R11 | [OWASP dependency management](https://raw.githubusercontent.com/OWASP/CheatSheetSeries/master/cheatsheets/Vulnerable_Dependency_Management_Cheat_Sheet.md) | Begin dependency analysis early; update, mitigate, and retest affected behavior | Scanning alone does not identify or fix every vulnerability |

## Findings and their effect on this game

### F1. Co-op must influence the design from day one

R03 and R09 support treating guest inputs as untrusted and checking permissions separately from data shape. A client being allowed to invoke an RPC does not make its claimed payout, score, or identity valid. Apply this to ticket purchases, business orders, fight results, and launch prerequisites. R07 helps choose transport, but transport cannot determine whether a claimed reward is legal.

Design consequence: prototype authoritative activity resolution and a durable money operation before adding a dozen minigames. A private player-hosted crew has a different fairness boundary from a central competitive economy; make that distinction explicit.

### F2. A whole-city scene is not the only way to create a coherent city

R03 supports network abstraction and separate channels; R05 describes scene-tree/threading constraints. They do not establish a performance budget for this project. The detailed-interior requirement suggests player-local presentation/zone loading while a shared host simulation stays alive. A person entering the gas station must not unload a friend's boxing match.

Design consequence: prove independent interiors, full-body versus first-person presentation, and maximum-crew busy scenes early. Use aggregate distant-business simulation, not thousands of NPC physics bodies as a proxy for depth.

### F3. Save tutorials are not a persistence/security architecture

R04 demonstrates serialization but includes educational scene reconstruction from saved file paths. R10 explains why letting untrusted data select executable types/objects is dangerous. We should instead map validated stable content IDs to bundled allowlisted resources.

Design consequence: world versions, data-only schemas, money precision, persistent receipts, recovery copies, and interrupted-save tests are required. A Steam Cloud toggle would not resolve competing host worlds or duplicate awards.

### F4. Commercial distribution needs an asset/dependency rights chain

R01/R02 support commercial Godot use while requiring license notices, including relevant third-party components. The project must separately track models, textures, animations, fonts, audio, plugins, voice, and generated assets. R11 supports dependency management from the start.

Design consequence: maintain an asset register and dependency manifest before content production expands. An original billionaire archetype and invented businesses are stronger default identity choices than relying on real celebrity likenesses and brands. This is a design recommendation, not a legal clearance.

### F5. Trillion-dollar pacing is a game-design problem we can already quantify

The exact-arithmetic worksheet in `tools/economy_scenarios.py` shows $3T at $1M/minute takes 50,000 hours. It also shows how a made-up phase-rate curve can reduce earning time to 24.17 hours, and how fourfold income shrinks that to 6.04 hours. These are computed consequences of our inputs, not external research findings.

Design consequence: the rocket-tycoon phase needs industrial-scale contracts, production tradeoffs, and escalating capabilities. Test both crew-size scaling and whether a player understands why their money grew. Do not label a static table as balance validation.

### F6. The $5 scratcher opening needs a guaranteed recovery route

Our invented odds produce a negative expected ticket return and a nontrivial chance of losing all opening money. That conclusion follows from the stated probabilities, not research on real lotteries. Host-committed outcomes and durable receipts address reconnect/reload abuse as a state-integrity problem; they do not make local player-controlled saves cheat-proof.

Design consequence: zero-cost work must be visible in the opening station. Scratchers are flavor and risk, not the only progress path. A casino should not be an expected-profit prerequisite for funding Mars.

## Comparable games: hypotheses to investigate, not completed live research

**User-prioritized reference (separate research record):** [KEEP GAMBLING](https://store.steampowered.com/app/3720460/KEEP_GAMBLING/), Steam app 3720460. The user supplied this exact URL. A direct verified-HTTPS request to this page also returned `Tunnel connection failed: 403 Forbidden`; its content/gameplay has not been read. Current environment status still shows the research-domain draft has not reached the running network policy. Examine the page when accessible and record which elements the user values. [OPENING_SCRATCHER.md](OPENING_SCRATCHER.md) contains design proposals for our project, not a researched account of this reference. No new source was successfully retrieved for this addition. Per the user's instruction, keep reference names/comparison framing out of the standalone Claude handoff.

These titles are useful reference points from general game knowledge. Store descriptions, current content/features, prices, review counts, sales, and developer claims were NOT verified this session. No commercial-performance inference is made.

| Reference | Research question | Potential lesson for our prototype |
| --- | --- | --- |
| [Big Ambitions](https://store.steampowered.com/app/1331550/Big_Ambitions/) | How does it connect moving through a city to operating and scaling businesses? | Make ownership visible in familiar places; inspect repetition and management burden |
| [Schedule I](https://store.steampowered.com/app/3164500/Schedule_I/) | How do co-op players divide labor, production, and expansion? | Study shared objectives and role usefulness without copying its setting or pipeline |
| [Tower Unite](https://store.steampowered.com/app/394690/Tower_Unite/) | How are very different activities made readable in one social space? | Shared interaction language and smooth transitions matter |
| [AdVenture Capitalist](https://store.steampowered.com/app/346900/AdVenture_Capitalist/) | How do large-number milestones stay legible, and when do choices collapse into waiting? | Visible scaling can help; avoid replacing the city with passive timers |
| [Moving Out 2](https://store.steampowered.com/app/1641700/Moving_Out_2/) | How do physical jobs remain readable with teammates sharing space? | Cooperative mistakes can produce comedy if recovery is fast and blame is limited |
| [Gas Station Simulator](https://store.steampowered.com/app/1149620/Gas_Station_Simulator/) | What makes close-range service work and property improvement satisfying? | Check interaction feedback and how much detail players actually notice |
| [Kerbal Space Program](https://store.steampowered.com/app/220200/Kerbal_Space_Program/) | How does visible construction make experimentation and failure meaningful? | Our tycoon needs readable tests and bottlenecks; do not promise comparable simulation depth |

The first five store pages were attempted and blocked; the last two are queued references, not fetched sources. Competitors' existence does not show demand for this exact blend, nor does it prove our combination is commercially distinct.

## Follow-up market research protocol

1. Live-check official descriptions and current gameplay footage for 5–7 comparables. Record date, version, player count, camera, core loop, price/discount context, progression, and late game.
2. Record a dated, reproducible sample of positive and negative reviews about grind, empty environments, co-op friction, job depth, and endgame. Separate recurring patterns from individual anecdotes. Do not claim statistical representativeness from a convenience sample.
3. Play or watch complete early/mid/late loops with timestamps. Ask where control and decision-making change, how much time is spent traveling/waiting, and how players recover from failure.
4. Build an asset/workload estimate for the proposed gas station, street block, food activity, rocket board, and networked characters. Count distinct animation/interaction families as well as models.
5. Test the short pitch and gray-box slice with target adult co-op players. Measure comprehension, useful contribution, repeat-play interest, and the transition into management. Ask for observed behavior before purchase-intent claims.
6. Only then develop pricing, positioning, launch scope, and commercial forecasts. Review counts are not direct sales or revenue measurements.

## Blocked primary-source verification queue

| Source | Check before relying on it |
| --- | --- |
| [Steamworks onboarding](https://partner.steamgames.com/doc/gettingstarted/onboarding) | Partner identity, business/tax/bank setup, app fee, lead times, acceptable content |
| [Steam review process](https://partner.steamgames.com/doc/store/review_process) | Store/build submissions, current review times, retry expectations |
| [Content survey](https://partner.steamgames.com/doc/gettingstarted/contentsurvey) | Accurate violence, simulated gambling, adult themes, sexual content, and applicable AI disclosures |
| [Steam networking](https://partner.steamgames.com/doc/features/multiplayer/networking) | Lobby/auth/transport choices, SDK terms, relay availability and integration |
| [Steam Cloud](https://partner.steamgames.com/doc/features/cloud) | File selection, limits, sync lifecycle, conflict UX and supported APIs |
| [Godot stable documentation](https://docs.godotengine.org/en/stable/) | Match all selected APIs/export guidance to the pinned supported stable release |

Detailed Steam planning is in ROADMAP_STEAM.md. Those links are a verification backlog, not citations for facts claimed to have been checked today.

## Research conclusion

The strongest concept hypothesis is the evolving relationship between a familiar city and a visibly growing space company, with detailed first-person jobs inside a third-person co-op world. The biggest unresolved risks are enjoyable activity depth, camera/zone/transport integration, the production cost of many unique interiors, progression into trillions, and release-policy verification. A small co-op gas-station-to-first-rocket slice can test several of these together; a large city full of untested activities cannot.
