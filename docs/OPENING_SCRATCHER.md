# Opening concept: the gas-station scratcher game

Status: working design for the user's gas-station opening. Mechanics and upgrade paths below are proposals unless explicitly approved.

## Design direction

The opening should be a substantial progression game inside the gas station. The proposed $5 start, detailed first-person interiors, co-op, city businesses, and rocket-tycoon endgame remain the foundation. Ticket rules, upgrades, and progression pacing still need to be selected and tested.

## Proposed identity

Start with $5, buy a cheap fictional scratcher, reveal it at a worn counter, and decide whether to reinvest, upgrade your setup, save toward a business, or take a nearby job. Over time the station becomes a familiar place with new stock, customers, staff, and eventually an ownership opportunity.

The central choice is **risk another purchase, improve future returns, or turn winnings into a lasting asset**. The player chooses when to leave the counter; the city is accessible without finishing a long mandatory gambling tutorial.

Build the identity through the physical station, co-op participation, original ticket art and rules, distinctive characters, and the transition into city ownership. Develop consistent UI, sound, writing, and branding for this project.

## Core loop

1. Inspect an available ticket's price, rules, possible payouts, and any relevant collection rewards.
2. Buy a ticket using personal money, or explicitly approved shared funds.
3. Host commits the ticket and outcome once. A tactile scratching action or an accessible instant reveal uncovers it.
4. Settle the cash result and any durable collection/progression result exactly once.
5. Choose the next investment: another ticket, a strategy upgrade, savings toward a business, or work elsewhere.
6. Unlock a different ticket family or station interaction through a clear milestone.

Scratching is presentation and interaction, not a claim that a player's mouse movement secretly improves their odds. The decisions between purchases must carry the strategic depth.

## Proposed ticket families

Working names and rules are placeholders, subject to user decisions and playtesting.

| Family | Readable reveal rule | Role in progression | Tradeoff |
| --- | --- | --- | --- |
| Pocket Change | Match a small set of symbols on a cheap ticket | Teaches buying, revealing, and collecting | Low entry cost; modest ceiling |
| Block Party | Reveal neighborhood symbols with several published winning combinations | Encourages choosing a ticket based on the current collection goal | Collection progress versus immediate cash return |
| Launch Fund | Reveal parts of a fictional launch-themed diagram using fixed published rules | Visually foreshadows the space-company ambition | Higher stake and variance; not the only way to fund progress |

A ticket's theme must not imply that winning a picture of an engine gives the crew a real rocket engine unless that is deliberately specified and balanced. Early collectibles can unlock contacts or cosmetics; industrial parts should still come through the later tycoon systems.

## Upgrade directions

Separate upgrades that change convenience, rewards, and strategy. Before buying, show exactly which future tickets they affect. Purchased tickets retain the rules/outcomes they were issued under.

- **Convenience:** clearer reveal cues, quicker reveal option, sorting and collection display. Essential accessibility settings remain free.
- **Collection strategy:** choose between two collection goals before a purchase, or unlock a different ticket family. Choices should matter more than buying every percentage bonus in order.
- **Economic progression:** an explicitly fictional payout bonus, a published change to future-ticket odds, or a discounted batch offer. Show the adjusted rules honestly; never retroactively change a bought ticket.
- **Station relationships:** a visible milestone unlocks a stocking contract, supplier introduction, or ownership discussion. This links the opening to city careers.

Any bonus paid by a game progression system is accounted for as such. It is not realistic lottery advice. A positive effective expected return after upgrades can be an intentional fictional design choice.

## Economy revision from the first notebook

The first worksheet used invented odds with a $0.72 average return per $1 ticket. That remains a useful example of why zero-cash recovery matters; it is **not the selected balance for this opening**.

Choose among these models after a small prototype:

| Model | What makes it progress | Risk to test |
| --- | --- | --- |
| Negative cash return, durable collection progress | Tickets build unlocks while work supplies cash | Can feel like a chore tax or punish an unlucky opening |
| Near-break-even base tickets, strategic bonuses | Collection/upgrade choices create positive long-run progress | Needs legible variance and economically meaningful choices |
| Explicitly profitable fictional incremental tickets | Authored upgrades create a self-contained early earning career | Can dominate every starter job or collapse into repetitive clicking |

Working recommendation: prototype the second model first, while leaving room for the third if it better captures what the user enjoys. No model is approved. Measure distributions and losing streaks, not only mean return.

Keep zero-cost work available even with positive expected return: a profitable-on-average ticket can still lose every dollar in a short session. Do not require a jackpot, a daily reward, real-world payment, or starting over to recover.

## Co-op behavior

- Multiple players can reveal separate tickets at counter stations or a shared table, without making everyone wait for one animation.
- Each ticket has one owner, one committed outcome, and one settlement. Watching or assisting does not duplicate its payout.
- A crew can choose to pool savings toward a business, with the same explicit spend permissions as other activities.
- Friends can leave to do deliveries, cook, or explore. Their job income and ticket progress belong to the same consistent crew world.
- Optional shared collection goals can reward cooperation. Define one bounded team reward; do not multiply it accidentally for every connected player or allow repeated join claims.
- Spectators can see a reveal without receiving secret/unrevealed outcomes prematurely. If the host is a player, we still cannot promise secrecy against host-process modification.

## Connecting to the larger campaign

Proposed arc: **$5 customer → regular at the counter → several viable money-making choices → first lasting asset → station/business ownership → supply and logistics network → rocket company**.

A first ownership conversation should ask the player to invest capital and take responsibility for an operation. A ticket win alone should not automatically confer a whole property without a deliberately authored story event. Keep initial ownership costs, ticket payout scales, and job rewards as balance variables until measured.

Later visits can reveal changes in the same space: a staffed counter, better storage, fleet contracts, a crew photo, and a launch broadcast. This makes the opening part of the city's history rather than a disconnected game before the game.

## Small prototype and acceptance evidence

Prototype one original ticket family, one meaningful progression choice, a collection milestone, a zero-cost recovery task, and an exit into the street. Avoid producing a full catalogue before the basic loop is enjoyable.

Observe whether a new player can explain the rules, see why an upgrade matters, choose to save or reinvest, recover from losing all cash, and join a friend doing a different activity. Test both slow/manual reveal and instant reveal without changing rewards. Check that reconnect/reload/reveal spam never rerolls or repeats a payout.

Before expanding, simulate bankroll paths for the proposed $5 start at each upgrade state; report median and slow-tail time to first unlock, frequency of bankruptcy, recovery-work time, and outlier jackpots. The current economy worksheet does not model this system.

## Next design decisions

Decide the first ticket's rules, how long the opening should last, whether collection progress survives losing all cash, which upgrade offers the first meaningful choice, and how early business ownership becomes visible. Then write the exact state transitions and test the opening with a small co-op gray box.
