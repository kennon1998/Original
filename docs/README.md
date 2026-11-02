# Original: living game-design notebook

Updated: 2026-11-02. Status: discovery and preproduction; no playable game exists yet.

The direction is a **stylized 3D co-op city game with third-person streets and detailed first-person interiors**, with **adult satire and implied adult content**. A proposed **$5 gas-station/scratcher opening** grows through street work and businesses into a **rocket-ship tycoon** and a few-trillion-dollar Mars program.

## Read in this order

1. [Original prompt](ORIGINAL_PROMPT.md): the user's words and confirmed follow-up answers.
2. [Concept](CONCEPT.md): proposed identity, city, progression, and first playable.
3. [Systems](SYSTEMS.md): activity depth, businesses, careers, co-op, and the rocket.
4. [Economy](ECONOMY.md): trillion-dollar pacing, accounting, progression, and simulation assumptions.
5. [Research](RESEARCH.md): sources, findings, comparison hypotheses, and evidence gaps.
6. [Technology and security](TECH_SECURITY.md): engine evaluation, co-op authority, saves, threats, and validation.
7. [Development and Steam release](ROADMAP_STEAM.md): deliverables and exit gates from prototype through support.
8. [Decisions](DECISIONS.md): confirmed choices versus open proposals.
9. [Claude handoff](CLAUDE_HANDOFF.md): a copyable starting brief and the next bounded task.

Supporting evidence: [source retrieval manifest](research/source_manifest.json) and [economy scenario results](research/economy_scenarios.md). Reproduce the latter with `python3 tools/economy_scenarios.py` from the repository root.

Latest focused brainstorm: [gas-station scratcher opening](OPENING_SCRATCHER.md), covering tickets, upgrades, co-op, and the transition into city ownership.

Latest design review: [city careers and progression](CITY_PROGRESSION.md), with seven proposed chapters, additional jobs, branching careers, and income scaling from the last $5 to a commercial space company. Numbers are tuning proposals; the earlier five-phase worksheet does not predict this new progression's length.

For Claude, share [CLAUDE_HANDOFF.md](CLAUDE_HANDOFF.md). It is a self-contained game brief, with design requirements and proposals expressed directly. The original conversation archive and comparative research are separate working records and are not required attachments.

## How to use this notebook

- The user's prompt and confirmed answers outrank recommendations here.
- A proposal is not a commitment. Keep an explicit decision log when we settle something.
- Develop one system at a time against a shared world, economy, and co-op model.
- Every substantial system should eventually specify inputs, decisions, failure/recovery, progression, connections, co-op behavior, save state, balance knobs, accessibility, and tests.
- Preserve the large vision while testing a small, complete piece of it first.
- These documents do not claim current Steam approval, completed market validation, a production-ready security implementation, or a fixed release date.

## Research boundary

Eleven public primary-source documents were retrieved and inspected. Steamworks and Steam store pages were blocked by the environment's network policy. Their links are recorded as **unverified**, not represented as live-checked research. Three research domains were added to the environment configuration draft; saving that draft does not apply or publish it. See RESEARCH.md for the next verification pass.
