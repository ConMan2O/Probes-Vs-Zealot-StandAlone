# Nightfall: notes for players

[README.md](README.md) has the overview and the basic controls. In the game, How to play has a plan for each side and every key.

## Play

Practice: choose the Probe or the Zealot, the strength of the computer, and start. Two players: one hosts, the other finds the match in the list or enters the address of the host. Both machines need the same build and TCP port 42771 must be reachable. It is a direct connection for a network you trust. A lost connection ends the match.

The match keeps running while menus are open. Hover over any command for its cost, its limits and its key. Options, Controls changes every key.

## Orders

Hold Shift to queue orders. Straight lines show the queue while Shift is held. Rally points work the same way: right click sets one, Shift and right click adds the next, and mineral fields count too. Escape cancels a target or a plan.

Salvage returns the cost of a building at once. Tiers that a rebuilt Generator got back for free are not paid out.

## The Probe

Stay near your truck: it is faster than you and one hit kills you. The first Generator is free. Depots train miners and replace a lost vehicle. Automated Miners turn into mines that earn gas and watch the area. Choose two powers early, one for control and one for mobility. They stay for the whole match.

Points of a turret raise your income in steps, eight at most. Walls and turrets on a narrow ramp hold the Zealot, but every hit on them pays the Zealot. The Ancient Library is the way to the Invocation of Doom, which wins the match.

## The Zealot

You leave after 40 seconds. Buy gear first: everything sells for its full price. Scan any spot of the map, look at mineral bases, dead ends and high ground, and follow the mines. Damage pays minerals and the Generator pays best. The shop heals you, and Recall brings you back there.

Buildings you have seen stay visible in the fog the way you last saw them. A cloaked unit in your sight leaves a faint shimmer.

## Zealot bodies

The Hangar offers four Zealot skins, Crimson, Harrow, Anvil and Oni, each with its own model, moves and portrait. Every skin comes with its own chromas, and any glow colour can be worn on top. They change the look only, never the rules.

- **Crimson:** a black steel knight with two swords; thin light seams run over chest, forearms and shins.
- **Harrow:** a reaper with a light scythe.
- **Anvil:** a siege walker with a hammer.
- **Oni:** a horned samurai in ox-blood scales, armoured legs and a torn cloak, whose katana burns white hot at the tip.

The Glow row gives any body another colour to burn in; the one it wears by nature is marked. How the models are made is in `ArtSource`, one folder per body; `ArtSource/zealots/grade.py` is the last colour pass of the three.

## Probe bodies

The Probe page works like the Zealot page: pick a body, then one of its chromas. Besides the Standard Probe there are three bodies of their own, free from the start, each with six chromas. Two of the six are free, the others come with levels and ranks.

- **Strider:** walks on four legs.
- **Orb:** a floating ball with one eye and two turning rings.
- **Beetle:** a horned scarab on beating wings.

Their sources are `strider.py`, `orb.py` and `beetle.py` in `ArtSource/art-units`; `probe_kit.py` holds what they share: parts, baking, the zone map for the chromas and the portraits. The chroma colours are read from `Assets/Hunt/Skins.cs`, so there is one place to change them.

## Graphics settings

Options, Graphics. Every setting shows the same game; only the cost changes.

- High: full picture, sharpest shadows, contact shading.
- Medium: 85 % of the pixels, two shadow layers, lighter models a little sooner.
- Low: 70 % of the pixels, one shadow layer, half-size textures, no contact shading. About a third of the graphics card time of High.

Models carry lighter versions of themselves, made at import, and use them when they are small on screen. The Zealot is the hooded steel knight in the menu, the portrait and the match, always from one model.
