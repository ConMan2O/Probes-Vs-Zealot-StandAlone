# Portrait backdrops
Seven 1024x1024 pictures that stand behind the live portraits. Modelled, lit and rendered in Blender 5.2 (Cycles, OptiX), no outside textures.

    blender -b --factory-startup -P make.py -- all                         # final pictures into ../out
    blender -b --factory-startup -P make.py -- hall_zealot size=512 samples=140 out=some/folder
    python sheet.py <portrait folder> [more folders]                       # ../out/sheet.png

- `kit.py` shapes, worn materials, rock, crystals, lights, haze, camera, render and grade (`grade` sets the average brightness)
- `png.py` PNG read / write, resize and compositing with numpy
- one file per scene with `build()`; it returns the grade settings, `mean` is the average brightness (0..1 sRGB code value)

`bay_probe` Probe, `hall_zealot` Zealot, `yard_build` buildings, `mine_worker` miners and construction workers,
`armory_merc` hired soldiers, `garage_truck` transport, `cavern_mineral` mineral fields.

`garage_truck`, `yard_build`, `cavern_mineral` and `mine_worker` use `stand()`: exactly the camera of the live portrait (24 degrees both ways,
at (0, -12.5, 2.9), 7 degrees down, model foot at the origin), so the model stands on the pictured ground. `pool()` is the light on that ground:
it comes from (-3.2, -4.7, 9), front left and above, so a contact shadow falls to the back right.

    blender -b --factory-startup -P make.py -- garage_truck size=512 samples=80 test=1 out=some/folder

`test=1` also writes `<name>_test.png` with a grey stand-in and its shadow (`dummy.py`). `python stand_sheet.py <that folder> <sheet.png>` puts the pairs together.
