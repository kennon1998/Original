# Development path and Steam release gates

Status: proposed workflow, not a schedule or a claim of Steam eligibility. Current repository contains the design notebook and a small economy analysis tool; no playable game or Steam app exists here.

## Development sequence

| Phase | Concrete deliverable | Exit evidence |
| --- | --- | --- |
| 0. Discovery | Current notebook, target audience, concept boundaries, user decisions, verified-source backlog | User's direction preserved; proposals and gaps labeled; next experiment defined |
| 1. Feasibility / engine spike | Two-machine co-op gray box with street, first-person gas-station interior, one job, one money transaction, save/rejoin | Independent zones/cameras, correct reward/recovery, exported build, remote transport works |
| 2. First playable | Proposed $5 opening, optional scratchers, zero-cost recovery task, food shift, basic shared account | New players can earn, fail, recover, cooperate, and explain the goal |
| 3. Vertical slice | Small polished block, one business with staffing/supply, visible rocket demonstration and tycoon board | Art/interaction standard proven; shared progression and save integrity demonstrated; fun observed |
| 4. Production foundation | Content pipeline, automated exports/tests, asset register, budget, prioritized activity specs | New activity can be added without bespoke economy/network/save code every time |
| 5. Alpha | Chosen campaign content playable from street start to Mars; rocket-tycoon mid/late game | No mandatory missing systems or progression dead ends; 1/2/target-max crew runs possible |
| 6. Beta | Performance, balance, accessibility, localization, security and save stabilization | Representative players finish; major defects tracked and fixed; regressions controlled |
| 7. Release candidate | Final candidate build, truthful store assets/disclosures, rights records, support and recovery plan | Clean-machine and branch tests, Steam reviews as required, release checklist signed off |
| 8. Launch / support | Controlled release, monitoring, support, hotfix and rollback capability | Released build matches approved claims; issues triaged without breaking saves |

Do not attach dates or total cost until team capacity, art budget, engine, and slice scope are known. Estimate after the slice provides actual production rates. Co-op, camera/interior detail, and the rocket-tycoon phase are core requirements, not features silently deferred to a sequel.

## Scope sequencing

Preserve the original building catalogue in SYSTEMS.md. For production, prioritize by value and cost after the slice: boxing/entertaining may add distinctive skill play; marketing may begin as a shared support system; grocery logistics can expand from the supplier interaction. Casino, implied adult venue, arena beasts, broker, aircraft, and fleet service each need a full design/asset/network estimate before entering launch scope.

Late game needs enough rocket-tycoon substance to deliver the user's latest direction: contracts, facilities, staff, component supply, testing, capacity bottlenecks, and launches feeding the Mars program. A city with many starter jobs and a single "buy rocket" button would not satisfy the concept.

## Steam policy verification status

Direct Steamworks pages were blocked during this session. The following is a **planning checklist**, not verified current policy. Read the live official documents and the Steamworks partner dashboard before setting dates, making purchases, or promising acceptance.

Historically published planning baselines include a US$100 Steam Direct fee per app, a waiting period of at least 30 days after the fee, a public Coming Soon page for at least two weeks, and separate store/build reviews. These figures and their exceptions, recoupment conditions, taxes, currencies, and current applicability were **not live verified** here. Treat them as things to check, not binding or current release facts. Do not schedule launch from assumed minimums; allow review and rework time.

Official starting points: [onboarding](https://partner.steamgames.com/doc/gettingstarted/onboarding), [review process](https://partner.steamgames.com/doc/store/review_process), [content survey](https://partner.steamgames.com/doc/gettingstarted/contentsurvey), [Steam Direct fee](https://partner.steamgames.com/doc/gettingstarted/appfee), [release process](https://partner.steamgames.com/doc/store/releasing). Links beyond the attempted-source manifest are queued reference URLs and require checking too.

## Partner, rights, and content preparation

- Establish the publisher identity, tax/bank information, agreements, and authorized access through Steamworks. Never put publisher/upload credentials in the game or ask for their values in chat.
- Clear the final title and original branding; record rights for all shipped assets, plugins, audio, fonts, animations, voice, and marketing material. Use fictional billionaires and companies until any real-world use has appropriate review.
- Describe fighting/injury, gambling/scratchers, adult language, implied sexual themes, and animal-combat treatment accurately. The content survey and target-market rating rules must reflect the implemented build, not only our intended tone.
- Keep casino/scratcher currency earned in game, with no cash-out, purchases of wager currency, player stakes, or marketplace instruments in the proposed model. That is a scope choice, not proof that all gambling-related distribution rules are satisfied.
- Maintain provenance for AI-assisted code/assets and check applicable Steam AI-content disclosures against current wording. Distinguish development tools, pre-generated shipped content, and runtime generation rather than assuming one blanket disclosure rule. No runtime generative AI feature is required by this concept.
- Confirm market-specific classification, age/content restrictions, and data/privacy obligations for the actual release territories. Do not promise a universal age rating from the phrase "implied adult content."

## Store page and positioning

Working promise: **"Turn a $5 city hustle into a co-op rocket empire."** The exact opening remains proposed. Show real gameplay that communicates third-person streets, detailed first-person jobs, active/passive ownership, and the late-game assembly/launch loop.

Store copy should disclose the actual supported player count, online co-op behavior, host-world ownership, host-exit behavior, controls, hardware requirements, mature themes, and any requirement to use Steam online services. Do not claim seamless host migration, always-online shared worlds, dedicated servers, or other unbuilt features.

Prepare capsule art, screenshots, trailer, localized text, accessibility feature information, and an accurate feature list in the current required formats. Use game footage that exists; label any pre-release prototype material. Wishlists, playtests, demos, and festivals are planning options whose current requirements and schedules need checking; they are not guaranteed marketing outcomes.

## Steam integration and build delivery

Use a development branch and suitable test entitlements under the actual partner account. Prove invite/join behavior, authentication/admission, transport, and reconnect on two separate networks. Include maximum-crew trials. A test app identity used by a tutorial is not a shipped product configuration.

Set up clean versioned exports, depots/packages/branches as appropriate, launch options, architecture, prerequisites, save locations, and crash/support metadata using the current SDK/docs. Keep debug tools and credentials out of release artifacts. Retain a known-good build and save-migration fixtures for rollback/recovery planning.

Achievements can mark meaningful progression (first business, first test, first launch) without rewarding exploits. Steam Cloud is optional and needs a deliberate host-world conflict design. Steam Deck/Linux and macOS support are optional until actually tested; a Linux-based development environment does not prove a Windows export or Deck certification.

## Release test matrix

| Area | Minimum evidence before a release claim |
| --- | --- |
| Installation | Clean Windows machine, no editor/runtime tools installed; first launch and update work |
| Core arc | $5 opening or chosen equivalent, zero-cash recovery, ownership, automation, factory/contract growth, Mars completion |
| Perspectives | Street/interior transitions, close-range interactions, FOV/motion settings, full-body representation, no interaction through walls |
| Co-op | 2 and target-max players, independent activities/interiors, simultaneous transactions, late join, drop/rejoin, host exit |
| Transport | Separate networks, common NAT conditions, relay/direct behavior as supported, loss/latency, version mismatch |
| Persistence | Crash during reward/purchase/save, no duplicate ticket or contract, backups, migration, corrupted save, Cloud conflicts if used |
| Economy | No overflow/negative-quantity exploits, viable recovery, no compulsory jackpots, tested crew-size pacing |
| Rocket tycoon | Bottlenecks readable, parts reserved once, rejected contract/failure recovery, launch prerequisites enforced |
| Performance | Busy first-person interior, city crossing, late-game factory, long session at intended crew size on minimum-spec hardware |
| Accessibility | Remapping, controller, readable UI/captions, color-independent cues, scratch reveal alternative, motion options |
| Security | Untrusted input limits, permissions beyond UI, dependency/secret checks, release artifacts reviewed |
| Content/rights | Current survey and applicable ratings/disclosures, cleared assets and title, accurate store claims |

These checks are planned and unrun. Record build ID, hardware, OS, network conditions, actual results, defects, and exclusions when they are executed.

## Launch and support

Before release, prepare a player-facing explanation of host-owned saves and backups, a private security contact, crash reporting with appropriate consent/minimization, known-issues notes, and a recovery path that does not ask players to post sensitive logs publicly.

Hotfixes should run the affected checks plus save compatibility. For a broken migration, preserve the old save and a recovery copy. Track progression blockers, lost progress, disconnects, performance, and accessibility issues separately. Avoid collecting financial or personal information the game does not need.

## Definition of "Steam publishable"

A release candidate is publishable only after it meets the current platform/account/content requirements, the actual build and store submissions pass required reviews, rights are in order, and the declared gameplay works at acceptable quality. A good concept document or successful local export cannot establish this. This session prepares the path; it does not claim publication readiness or platform approval.
