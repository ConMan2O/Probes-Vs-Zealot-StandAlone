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
