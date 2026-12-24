# Map survey: joined map (CTC) in StarCraft II

Walked and photographed in the running game on 2026-12-23, and checked against the map's own height data. Only sizes, positions and ideas were taken. All art in Nightfall is our own.

## Gaps and walls
- A cliff wall has its own strip, one cell thick. Nobody walks or builds on it. Corners are cut at 45 degrees.
- Nightfall used to count those strips as open floor, so many lanes were one or two cells too wide. **Fixed on every map taken from the original** (Aetherfall is our own and unchanged).
- Most ramps are 4 cells wide, so two walls close them. The inner ramp of the ring base is 8 wide.
- A one-cell row stays open between the statue and the gold plateau: the Probe fits, the Zealot does not.
- The C-shaped base keeps 10 cells open beyond the strict strips, so the Zealot can still reach all of its ledge.

## Landmarks
| What | Where (cells) | In Nightfall |
|---|---|---|
| Statue, 3 x 3, blocks the way | centre 118.5, 210.5, beside the shop | Added: the Watcher, own model. Temple Ruins and CTC |
| Four painted arrows to the shop | 84.6, 221.6 / 84.4, 198 / 164.8, 219.1 / 164.2, 189.1 | Raised plates, just as large as their arrows (`Parapets.Platforms`). They are speed regions 1-4 of the source: +1 speed for 5 s |
| Broken paving under the shop | about 8 cells around it | Added on every map except Aetherfall |
| Rows of trees | x 79.5 and 89.5 (z 163 to 178), x 78.5 (z 205 to 225) | Already there |
| Paved tops along the cliff edge | every plateau | Added: kerb and paved walk |
| Bare earth at walls and ramps, blue wall lights, crystals in thin lines | everywhere | Already there |

## Base shapes that make it play well
Ring base with a sunken court, stacked double base, thin C-shaped ledge, base with a narrow neck. Each has one obvious way in and one place to hide from it.

## Mechanics
- Already in Nightfall: gold ground opens at 5:00, automatic repair, two powers with quick relearn of the last pair, salvage everything with a double press, turret table over time, cloak field +10%, income display, hidden interface.
- Not taken: prices, sharing resources with an ally (Nightfall is 1v1), the Probe Spirit.
- Ideas for later: a message every few minutes on how long the match has run; a hint for the Zealot to check the gold bases.

## Where it lives
Walls: `Assets/Hunt/Resources/Build4Deck.bytes`, read through `World.Rim`. Statue: `World.Statue`, model `ArtSource/art-structures/statue.py`. Paving and kerb: `HuntDeck.shader` with values from `VfxStage.cs`. The files from before are in `Backups/2026-12-23-before-wall-strips/`.
