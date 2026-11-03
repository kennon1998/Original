# Original

A developing concept for a stylized co-op city game: start with a proposed $5 at a gas station, explore detailed first-person interiors, build businesses, and grow into a rocket company funding a mission to Mars.

This repository contains design records and Blender asset-building scripts. The local `BigCity/` directory contains a playable Unity gas-station prototype in a **separate Git repository**, ignored by this repository. Cloning this repository alone does not include the game.

For Unity setup, component ownership, and automated checks, see [BigCity/README.md](BigCity/README.md) in a workspace that includes that checkout. Historical design documents below describe the earlier preproduction plans.

## Start here

- [Complete design notebook](docs/README.md)
- [Standalone brief for Claude](docs/CLAUDE_HANDOFF.md)
- [City jobs, natural progression, and scaling income](docs/CITY_PROGRESSION.md)
- [Gas-station scratcher opening](docs/OPENING_SCRATCHER.md)

## Design and development records

| Document | Contents |
| --- | --- |
| [Concept](docs/CONCEPT.md) | Game identity, city, cameras, co-op, and rocket-tycoon endgame |
| [Systems](docs/SYSTEMS.md) | Activities, businesses, progression, and shared-world rules |
| [Economy](docs/ECONOMY.md) | Accounting, money scaling, recovery, and balance proposals |
| [Technology and security](docs/TECH_SECURITY.md) | Engine evaluation, networking, persistence, and planned validation |
| [Development and Steam roadmap](docs/ROADMAP_STEAM.md) | Development stages and release-verification gates |
| [Decisions](docs/DECISIONS.md) | Confirmed direction, proposals, and open questions |
| [Original prompt and conversation record](docs/ORIGINAL_PROMPT.md) | Preserved user brief and follow-up instructions |
| [Research](docs/RESEARCH.md) | Sources, findings, comparisons, and evidence limits |

The Claude brief is self-contained and excludes reference-game names. The conversation archive and comparative research are separate project records.

## Economy worksheet

Run from the repository root with Python 3:

```sh
python3 tools/economy_scenarios.py
```

[Saved results](docs/research/economy_scenarios.md) illustrate the arithmetic of invented inputs. They are not a playtested balance model. Current Steam requirements remain subject to verification where source access was blocked.

Research and design files saved for GitHub on November 2, 2026.
