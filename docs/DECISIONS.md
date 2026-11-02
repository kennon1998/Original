# Decisions and open questions

Recorded: 2026-11-01.

## Confirmed by the user

| ID | Decision | Source |
| --- | --- | --- |
| D001 | Original game, traversable city, small character, many building activities | Initial prompt |
| D002 | Active play and passive income should both matter | Initial prompt |
| D003 | Hustling and grinding fund a rocket to Mars; a few trillion dollars is the intended scale | Initial prompt |
| D004 | Systems should have depth; develop toward a secure, Steam-publishable game | Initial prompt |
| D005 | Maintain the original prompt, ideas, research, and a Claude handoff | Initial prompt |
| D006 | Stylized 3D with a third-person camera | Follow-up answer |
| D007 | Co-op is essential, including early prototyping | Follow-up answer |
| D008 | Adult satire with implied adult content | Follow-up answer |
| D009 | Design toward detailed first-person building/area interiors, with third-person city traversal | Latest user direction; exact camera controls/transition remain open |
| D010 | Late game becomes a rocket-ship tycoon game | Latest user direction |
| D011 | Use the user-named Steam game "Keep Gambling" as a reference for our own beginning | User supplied app 3720460; gameplay and preferred elements remain unverified |
| D012 | Claude's document/prompt should present the user's game idea directly without naming reference games | Latest user instruction; use the standalone handoff and keep research records separate |
| D013 | Review the design, suggest different city jobs, and organize a natural progression with scaling income | Latest user request; specific ladders, jobs, and numbers remain proposals |

## Working proposals, not approvals

| ID | Proposal | Why / what would change it |
| --- | --- | --- |
| P001 | Private 2–4-player crew; solo operation supported by the same host simulation | Test at both 2 and 4 players; exact player count is open |
| P002 | Host-owned persistent world, shared venture account, personal spending accounts | Avoid ambiguous cross-world asset ownership; change if everyone must host the same campaign |
| P003 | Windows PC first; controller and keyboard/mouse; Steam invites | Desktop release focus; platform additions require testing |
| P004 | Begin with an engine bakeoff and a Godot 4 prototype candidate | Godot license and APIs verified; Unreal/Unity current terms and exact Steam integration still need research |
| P005 | A stylized city whose rocket construction visibly transforms its skyline | Connect everyday city play to the end goal |
| P006 | Paid base game; no purchasable wager currency, cash-out, or pay-to-progress | Keeps the design focused; price and commercial model remain open |
| P007 | About $3T total rocket-program funding, split across real milestones | Distinguish gross revenue, valuation, operating expenses, debt, and committed funds |
| P008 | No real-world offline accrual in the first release | Co-op persistence is clearer; passive income runs while the world is active |
| P009 | Fictional brands, fictional billionaire archetypes, staged/animatronic lion option | Preserve satire and spectacle with an original identity; do not erase the original lion idea |
| P010 | One block: gas-station opening, free task, food activity, first business, small rocket milestone | Latest interior-camera idea increases scope; boxing moves to the next expansion |
| P011 | 25–40-hour first successful campaign as a pacing experiment | Must be measured with playtests; not a promised runtime or research result |
| P012 | Begin with $5 and optional scratchers inside a detailed gas station | User-origin candidate ("maybe"); always provide a zero-cost recovery job |
| P013 | Develop the opening scratchers into a substantial progression activity with original tickets/upgrades | Response to D011; specific mechanics and profitable/negative-return balance remain proposals |
| P014 | Seven overlapping chapters with branching careers: last $5, neighborhood, skilled work, ownership, networks, industry, space company | Gives players specialization and adds the missing bridge from city operations to aerospace |
| P015 | Scale income through skill, equipment, staff, capacity, outside customers, and technology; compare aggregate net crew income per real minute | CITY_PROGRESSION.md contains untested illustrative bands and operating examples; do not attach the earlier worksheet's campaign duration to them |
| P016 | Prioritize courier/logistics, repair/resale, and fabrication as candidate bridge careers | They link first-person tasks to ownership and rocket production; keep the first slice's scope unchanged |

## Important open decisions

1. Team, experience, budget, available development time, and access to Windows test PCs. These prevent credible calendar or cost estimates, but do not prevent concept work.
2. Exact player count; same-screen/split-screen is not assumed. Is asynchronous access to a shared world essential? That would change hosting/storage requirements.
3. Exterior camera distance, character proportions, and first-person interior transition. "Small figure" needs visual mockups: small-in-the-world versus miniature characters in a full-scale city.
4. Final engine after two-machine Steam transport, export, performance, and workflow checks.
5. How broad the initial city should be after the vertical slice, and which original activities are launch-critical.
6. Animal combat treatment, injury severity, and implied adult-venue presentation within the confirmed tone.
7. Marketing and piloting are treated as separate activities pending clarification of "marketing pilot".
8. Whether Mars is a victory sequence, playable landing zone, or a second campaign. Recommended initial scope: landing sequence and compact epilogue.
9. Whether guest characters can bring cosmetic unlocks between worlds. Recommended: no transferable money, inventory, or stock holdings.
10. Final title and trademark clearance. Proposed titles are brainstorming labels only.
11. Does the $5 opening apply per character or per crew? Working proposal: $5 per starting character, granted once, with no repeat-join cash grants.
12. Which opening mechanics and progression choices the user most wants. The user supplied the reference URL (Steam app 3720460); page content remains blocked/unverified. Source details live in the separate research record.

## Process

When a proposal is accepted, record who accepted it, when, and which documents change. Never label a question resolved merely because Claude or another assistant selected a default. Log research gaps separately from design decisions.
