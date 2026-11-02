# Technology, co-op, and security plan

Status: architecture proposals, supported by the sources in RESEARCH.md. No game networking, secure persistence, engine integration, or production security tests have been implemented yet.

## Engine decision: prove the difficult parts first

The game's hardest combination is a third-person city, detailed first-person interiors, independent co-op activities, persistent businesses, and late-game factories. A scripting-friendly engine alone does not solve Steam transport, asset production, or replication cost.

| Candidate | Why evaluate it | What must be demonstrated | Evidence limit |
| --- | --- | --- | --- |
| Godot 4 | Open source, MIT license, integrated scene workflow, documented multiplayer APIs; suitable candidate for a stylized prototype | Steam-compatible transport/plugin on two remote Windows machines, first/third-person cameras, independent interiors, reliable export, crowded-scene performance | Official license and docs read; no exact version/plugin/build validated |
| Unreal Engine | Candidate when 3D content workflow and established replication tooling fit the team | Team iteration speed, packaged build size/performance, Blueprint/C++ ownership, Steam integration and current commercial terms | Comparative hypothesis; current docs/terms not live checked |
| Unity | Candidate when the team already has C# and matching art/network tools | Chosen netcode/transport stack, package maintenance, build workflow, current licensing terms | Comparative hypothesis; current docs/terms not live checked |

Working recommendation: do a small Godot technical spike, with Unreal as a serious alternative if team experience or Steam integration favors it. Do not make an irreversible engine commitment from this notebook. Pin a supported stable engine release and matching export templates only after evaluation; the retrieved docs track `master`, not a pinned stable release.

Engine acceptance task: two players over separate home networks can invite/join, move through a third-person street, enter separate first-person interiors, complete a job, settle one transaction, reconnect, save, reload, and run an exported Windows build. Test a maximum-crew busy scene before locking city density. Localhost-only testing does not demonstrate consumer NAT/relay behavior.

## Proposed co-op topology

Private 2–4-player listen-server crew: one player's machine is authoritative for that world. Guests submit intentions, and the host validates and executes them. An optional solo session runs the same simulation with no remote guests.

This prevents ordinary guests from simply awarding themselves money or changing the shared world. It cannot guarantee fairness against a malicious host controlling their own process and save. Treat that as an explicit product boundary. No competitive ranked economy, real-money items, cross-world currency trading, or public authoritative market is proposed. If those become requirements, revisit hosting and trust.

Use Steam lobby/invite/identity and an appropriate Steam networking transport if the integration spike succeeds. Valve's open-source GameNetworkingSockets provides transport features but does not by itself grant Steam authentication, signaling, or Steam Datagram Relay service access. A lobby is discovery/coordination, not gameplay replication. Godot's default ENet support is not a built-in Steam integration.

Dedicated hosting, always-online shared worlds, seamless host migration, console cross-play, and persistent external services are separate decisions. Initial host exit: commit a safe checkpoint where possible, inform guests, and return to menu. A crash recovers the latest durable state. Do not falsely present host-owned progress as a cloud-hosted world everyone can open at any time.

## World and camera architecture

Keep the world simulation separate from scene presentation. Exterior and interior zones have persistent IDs. A player changing camera or loading an interior does not replace the host's entire scene tree or unload another player's mission.

- Third-person exterior uses one authoritative character body, with local camera collision and interpolation.
- First-person interior reuses that character identity and inventory. Local hands/tool animation can be separate presentation, while other players see a full body and valid held object.
- Prevent duplicated colliders, doubled movement, hand clipping, and interactions through walls after a perspective switch.
- Transition only when the host accepts the doorway/area interaction. Validate distance, zone, capacity, loading state, and spawn destination.
- Occupied zones remain simulated while at least one relevant activity/player needs them. Distant businesses use aggregate state instead of full NPC physics.
- Network interest rules send the state a player needs, including mission/crew summaries; players in different interiors should not require every animation update in the city.
- FOV, bob, motion blur, sensitivity, invert axes, captions, UI scaling, remapping, and controller interaction must work across both views. Instant/fade transitions can reduce motion discomfort.

Only one authoritative simulation advances stock, demand, staffing, manufacturing, and the world clock. Start with low-frequency business ticks and higher-frequency movement, then profile. Numerical rates such as 1 Hz business and 20–30 Hz movement are experiments, not guaranteed budgets.

## Domain services and state

Proposed boundaries: Session/Identity, World/Zone, Activity, Inventory, Economy/Ledger, Business, Contract, Reputation, Rocket/Production, Persistence. They share one authoritative command pipeline initially; this is not a microservice proposal.

Core records: `world_id`, `world_revision`, `schema_version`, `player_id`, `entity_id`, `business_id`, `activity_run_id`, `ticket_id`, `contract_id`, `transaction_id`, `simulation_tick`. Use stable IDs instead of accepting arbitrary scene paths from clients or saves.

Activity definitions specify entry costs, allowed inputs, host success rules, reward tables, accessibility options, and recovery. Data-driven definitions are bundled developer-owned content initially. Do not load arbitrary user scripts or resources as a shortcut to a content system; mod support is not a requirement.

## Example transaction flow

1. Guest sends `buy_ticket(request_id, vendor_id, ticket_type_id)`; no price, payout, balance, or invented player identity is accepted.
2. Host derives identity from the authenticated connection. It checks session/version, vendor proximity, ticket type, input size, rate limit, and spend permission.
3. Host reserves/debits the verified price and creates one ticket with one fixed outcome. A repeated request returns the existing receipt.
4. Host records the state transition in durable form before acknowledging it as committed. If an I/O failure prevents durable confirmation, return an explicit retry/error state rather than claiming success.
5. Reveal/claim uses the existing ticket; paying out atomically marks settlement and updates the ledger. A crash between stages recovers the recorded state.
6. Host sends a revisioned state update and a receipt. Reconnecting clients request missing state, not a second reward.

The same pattern applies to last-item purchases, contract completion, job rewards, rocket-component installation, and manufacturing orders. A write-ahead journal plus snapshots is one candidate; choose the actual persistence mechanism after testing. "Exactly once" is a domain effect achieved through durable transaction IDs and recovery, not a network-delivery promise.

## Threat model and controls

| Risk | Boundary and proposed defense | Demonstration needed |
| --- | --- | --- |
| Forged money, scores, inventory, fight hits | Host calculates outcomes; validate action state, range, timing, quantities, permissions | Modified guest attempts invalid awards, teleport interactions, and impossible hits |
| Duplicate/replayed purchases and rewards | Persistent idempotency, activity state machine, atomic reservation/settlement | Retry after loss, reorder, reconnect, and host restart |
| Simultaneous spending of last funds/item | Serialized authoritative commands and inventory/cash reservations | Two clients race for the same item/funds; one legal result |
| Peer attempts code execution | No untrusted object deserialization, script/resource loading, arbitrary RPC method dispatch, shell execution, or paths | Reject unexpected types, scene IDs, executable fields, and traversal paths |
| Flooding, oversized packets, parser exhaustion | Per-message byte limits before parsing, depth/count limits, bounded queues, rate limits, timeouts | Malformed/deep/huge input fails without unbounded allocation or host freeze |
| Spoofed identity or unauthorized join | Validate platform session identity and crew admission; do not trust display names or client claims | Reject unauthorized, stale, mismatched, and duplicate identities |
| Unfair access to crew funds | Explicit roles and large-spend policy; no UI-only permissions | An unprivileged direct request is rejected and leaves no partial mutation |
| Save corruption or malicious imported state | Versioned data schema, size/type/range validation, backups, migration on a copy, allowlisted content IDs | Truncated/invalid/future-version save recovers or refuses safely |
| Integer overflow, negative quantities, price bugs | Integer money, bounds, checked arithmetic, host-issued quotes, explicit rounding | Boundary cases for caps, products, negative/NaN data, huge elapsed times |
| Account/secrets exposure | No publisher keys in client/build/repository; redact logs and diagnostics | Inspect exported artifacts, CI output, and crash bundles |
| Vulnerable plugin or build dependency | Pin trusted versions, record provenance/licenses, monitor advisories, test updates | Rebuild from pins; inventory covers plugins and native binaries |
| IP exposure/connection abuse | Prefer supported relay/privacy features where available; verify actual transport behavior | Two-network test and documented relay/direct fallback behavior |

Transport encryption protects traffic in transit; it does not validate a player's game actions or make a host trustworthy. Checksums detect accidental corruption; they do not authenticate a save against a player who can replace the checksum. Obfuscation and client-embedded secret keys cannot make a local economy tamper-proof.

## Save and recovery design

Separate world state from local settings. Host world contains crew/player-in-world progression, business state, ledger, production, and contract outcomes. Guests retain local accessibility settings and possibly non-economic profile cosmetics if deliberately designed.

Candidate save strategy: journal committed operations and periodically write a validated snapshot to a temporary file, flush as supported, then replace atomically on the same filesystem. Retain several rotating backups. Never overwrite the only good save before validating a migration. Use bounded logs and compact safely; a transaction replay window must not expire while retries can still affect old activities.

Store stable content identifiers and map them through an allowlist. Godot's educational save tutorial reconstructs scenes from saved filenames; copying that pattern unmodified for shared/imported data would violate this design's trust boundary. Likewise, use data-only parsing instead of enabling object decoding on network or save input.

Steam Cloud, if added, synchronizes defined files; it is not a conflict-free shared server. Preserve conflicting host worlds rather than silently merging money or choosing a newer timestamp. Test offline edits on two machines, interrupted sync, stale backups, and recovery UI. Exact Cloud behavior/API setup still requires live Steamworks verification.

## Build and operational security

Version-control code and source assets; choose large-asset storage deliberately. Record author/source, license, receipt, redistribution rights, and attribution for every dependency and asset. No asset is cleared merely because it is free or AI-generated.

CI should use least-privilege credentials, secret scanning, pinned tool versions, reviewable build scripts, dependency inventory/advisory checks, reproducible version labels, release hashes, and smoke tests. Keep Steam upload credentials and signing certificates in a secure build environment. Signing may improve publisher identity/trust but is not claimed to be a universal Steam publishing requirement.

Do not add kernel anti-cheat to a private co-op game by default. The higher priorities are safe parsing, shared-state integrity, reliable saving, dependency upkeep, and a way to report vulnerabilities privately. If a real vulnerability appears, preserve evidence, patch/retest, and coordinate disclosure; do not publish exploit details before mitigation.

## Verification ladder

1. Domain arithmetic/state transitions: boundaries, conservation, authorization, cancellation, refunds, and duplicate outcomes.
2. Persistence: kill process around commit, inject I/O failure, reload/migrate corrupted and older copies, confirm no duplicate grant.
3. Co-op integration: simultaneous interactions, split interiors, guest drop/rejoin, host exit, late join, version mismatch.
4. Network impairment: latency, jitter, loss, reorder, bandwidth restriction, and bounded malicious input.
5. Exported-client trials: real Windows PCs, different home networks, Steam invitations and relay/direct cases.
6. Performance/accessibility: busy interiors and factory late game at target crew size, settings in both perspectives, controller and keyboard.
7. Release audit: assets/licenses/content disclosures, dependency findings, no leaked secrets/debug paths, backups/support readiness.

These are planned gates. This session only ran the arithmetic research tool and document checks; none of these game-security gates has passed yet.
