# Nightfall — Orbital Foundry

Run Nightfall.exe from the extracted folder, or Builds/Nightfall-Grid/Nightfall.exe in the project. In Unity, open Assets/Scenes/Nightfall.unity and press Play. Geometry and units load at runtime. Build4World.blend holds the base terrain and stations. Foundry.blend contains the eight model designs. The game adds grass, parapets, minerals and effects in Unity.

## Play

Choose a sector and practice as either role. For LAN, the runner selects Host LAN match. On another machine running the same build, the hunter enters the host's local IPv4 address and chooses Join. TCP port 42771 must be reachable. This is an experimental direct connection for a trusted LAN. Both peers simulate the same commands. It has no matchmaking, resynchronization or reconnect.

Select your unit with F1 or F2 and right click a destination. Escape cancels targeting, leaves the match, or exits from the menu.

## Interface

The camera starts free. Click the padlock above the minimap or press Y to toggle follow mode. Amber means locked. Arrow keys, middle drag and minimap navigation release the lock. Hover over a command to see costs and requirements. Click a portrait in a multiple selection to select that unit or Shift-click to remove it.

## RTS controls

| Action | Input |
| --- | --- |
| Select | Left click or drag a box. Shift toggles a unit. Ctrl click or double click a building to select visible buildings of its type. |
| Cycle selection | Tab |
| Move, stop, hold, patrol, attack move | M, S, H, P, A. Target with left click. The hunter attacks automatically. The runner is unarmed. |
| Queue | Hold Shift while issuing movement, mining, build or rally orders. Straight lines show the stops. Costs are paid at placement. |
| Groups | Ctrl + 0–9 saves, Shift + digit adds, digit recalls, double tap centers. |
| Camera | Arrow keys, edge scrolling or middle drag. Wheel zooms. Alt + middle drag rotates and tilts. Home resets angles and zoom. Hold Space to center temporarily. |
| Camera bookmarks | Ctrl + F5–F8 saves, F5–F8 restores. |
| Minimap | Left click or drag to pan. Right click to issue a destination with your unit selected. White outline shows the camera footprint. |
| Structure | Select one or more. R upgrades, K cancels and refunds, E repairs, X dismantles. Stay within five units. Upgrades take five seconds. Generator upgrades require a wall. |
| Commands | L opens Abilities. B opens Build or the hunter shop. Escape or right click goes back. |
| Runner | In Build, press G for generator, B for wall, T for turret or A for advanced construction. G and T also work from the main card. |
| Hunter | Q scans any spot of the map, also walls and rock. W recalls, E cloaks. Left click the shop or press B to open it. Z, X and C buy gear near the shop. Buildings you have seen stay visible in the fog as you last saw them. Speed arrows give +1 speed for 5 seconds. |

## Learn abilities

The match keeps running while menus are open. Get moving first. Press L and pick one ability per row, in either order. Each pick is permanent until the next match. F fills missing choices from the last completed pair, defaulting to Void Prison and Cloak.

| Learn key | Ability | In play |
| --- | --- | --- |
| Q | Void Prison | Q stuns a visible hunter within 8 for 4s. Auto triggers within 3 unless toggled off. Cooldown 45s. |
| W | Chrono Boost | Q then click an owned structure within 10. Production, attack or upgrade speed increases 70% for 11s. Cooldown 72s. |
| Z | Cloak | W hides the runner and multiplies speed by 2.5 for 10s. Cooldown 40s. |
| X | High Speed | Permanent 60% increase. No activation required. |
| C | Teleport | W then click an allied building within 80 to jump beside it. Cooldown 20s. |
| V | Blink | W then click open terrain within 6. Four charges. Recover one every 40s. |

## Base economy

Build one free generator to earn gas. Add a wall before upgrading the generator. A Market trades gas for minerals. Upgrade it twice for better exchange rates. Select a Collection Depot to hire miners or open the automated mines submenu. Each miner and garrison hire uses one supply. Repositories add five supply. Hire defensive mercenaries at the Mercenary Center. Detectors reveal a cloaked hunter. The Ancient Library unlocks final defences and Invocation of Doom.

Press B to switch the existing command grid to Build. The rows use Q W E R, A S D F and Z X C V. A opens Advanced, then Z opens Turrets. B then C opens Mines. Press V or Escape to go back. A 5 × 5 guide shows valid and blocked placement cells.

Generators reach level 10, walls reach tier 18 and turrets reach tier 14. Turrets earn up to eight stacks of +3.5% generator income each. The points needed rise over time. Upgrade early turrets before their points expire, starting at five minutes.

Look for mineral crates every 25 seconds. Move the runner next to a crate within a minute to collect it. After ten minutes, collecting also pays the hunter. Press F3 to move the camera to the latest attack.
 Hover for cost and requirements. Salvage returns the full cost of a structure at once, salvaging the whole base takes five seconds and can be cancelled. Tiers a rebuilt Generator got back for free are not paid out. Options changes local appearance and size.

## Match strategy
* Hunter — Search ramps and high ground. Move adjacent to targets to attack automatically. Damaging structures pays credits. Return within six units of the shop to heal and buy gear using the bottom bar. Cloaked units and buildings in your sight leave a faint shimmer, clearer while they move. You can attack them only once you are a step beyond blade reach.
* The first unit to die loses, even if its buildings survive.

See Duel-source-notes.md for the source data and adjustments. Tools/extract_deck.py regenerates the terrain data. Ramps use linear slopes, platforms are planar, and partial movement masks collapse to one decision per tile. The units use static models and movement rotation. The rules, visibility, targeting and bots are standalone approximations.
In Unity edit mode, use Nightfall > Toggle world preview to inspect the full terrain and stations in Scene view. The preview is temporary and closes when you enter Play Mode.

## Graphics settings

Options, Graphics. Every setting shows the same game; only the cost changes.

- High: full picture, sharpest shadows, contact shading.
- Medium: 85 % of the pixels, two shadow layers, lighter models a little sooner.
- Low: 70 % of the pixels, one shadow layer, half-size textures, no contact shading. About a third of the graphics card time of High.

Models carry lighter versions of themselves, made at import, and use them when they are small on screen. The Zealot is the hooded steel knight in the menu, the portrait and the match, always from one model.
