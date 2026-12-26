# Nightfall

A dark one against one strategy game made in Unity. One player is the Probe: small, unarmed, a builder with a truck. The other is the Zealot: one armoured hunter who grows stronger with every hit. The first of the two to die loses.

![Choose your side](docs/sides.jpg)

## The match

| | Probe | Zealot |
| --- | --- | --- |
| Start | At once, with a truck | After 40 seconds, with 100 minerals for the shop |
| Income | Automated Mines, Depots and a Generator | Every point of damage pays one mineral |
| Strength | Speed, walls, turrets, mercenaries, two chosen powers | Scan, Recall, Cloak, Shadow Strikes and better gear |
| Wins with | Turrets, mercenaries or the Invocation of Doom | One clean hit, once the truck is gone |

![A base of the Probe](docs/match.jpg)

- Play against the computer on three levels, or against a person in the same network.
- Career with levels, ranks and rewards: four bodies with their own chromas for the Zealot and four for the Probe, glow colours, frames, banners and titles. Rewards never change the rules.
- One battlefield, the Sable Reach.

![The hangar, Zealot page](docs/hangar.jpg)

![The hangar, Probe page](docs/probes.jpg)

## Open the project

1. Install [Git LFS](https://git-lfs.com). The models and textures need it.
2. Clone the repository and open the folder with Unity 6000.7.1f1.
3. Open `Assets/Scenes/Nightfall.unity` and press Play.

## Controls

The game shows them under How to play, and Options can change every key. The basics:

| Input | Action |
| --- | --- |
| Left click, drag | Select one or several |
| Right click | Move, attack, repair, board |
| Shift | Queue orders and rally points |
| Q to T, A to G, Z to B | The command card, by position |
| U | Board or leave a vehicle |
| F1, Space | Go to your unit |
| F2, F4, L | All mercenaries, next Depot, last alert |
| Wheel, arrow keys, screen edge | Camera |
| F10 | Menu |

## What is where

- `Assets/Hunt`: the whole game in C#. `Duel` holds the rules and runs the same on both machines, `Hunt` shows them.
- `Assets/Hunt/Editor/SimTests.cs`: tests of the rules, run without graphics.
- `ArtSource`: the scripts that build the models, animations and pictures in Blender.
- [NIGHTFALL.md](NIGHTFALL.md): notes on play and settings. [TRAIN-MODE.md](TRAIN-MODE.md): vehicles. [Duel-source-notes.md](Duel-source-notes.md): where the numbers come from.
