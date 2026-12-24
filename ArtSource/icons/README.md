# Command icons
`stage.py` is the one lighting stage (camera, lamps, materials, signs, painted finish). Scenes: `abilities.py` powers, `orders.py` standard orders and signs, `units.py` workers and vehicles from the game models, `shop.py` equipment by tier.

    blender -b --factory-startup -P abilities.py -- <out dir> [names | all]

Copy the 256 px PNGs to `Assets/Hunt/Resources/Icons`. `painted.txt` lists them, so `ArtSource/hud/icons.py` (white glyphs) never draws over them. `NF_ART` can point at another folder of game models. `sheet.py` makes contact sheets, `card.py` a mock command card. Button rims: `ArtSource/hud/panels.py`.

Colours: cyan movement, gold time and economy, violet control, green build, repair and gas, ember the Zealot, ice blue protection, red cancel and destroy.
