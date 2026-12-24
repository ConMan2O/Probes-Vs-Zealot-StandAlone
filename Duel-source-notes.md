# Duel rules and source references

These notes use the unpacked `PvZ2U.SC2Map` in the supplied source ZIP. The bundled Build3 and separate Build4 may differ. The rules below refer to the standard time scale.

## Map and start

The archive contains several arenas on one terrain. `MapScript.galaxy` lines 9984–10336 select the playable region, reposition region 6 and set the hunter's movement speed. `Objects` contains the point coordinates. For example, Camping Trip uses region 2, a rectangle from (8.5, 160.5) to (79.5261, 247.5). Its center is point 13 at (43.2634, 211.9616). The next three centers use points 14, 15 and 9. The fourth arena sets speed to 4.75 where the first three use 3.75.

The original chooses a random runner position in region 6, a circle of radius 5.5, then spawns the hunter on the center point (lines 8276 and 9210). Lines 807, 8607 and 8627 set the 40-second timer and apply ProbeStartupSpeed. BehaviorData.xml gives the runner +2 movement speed for 40 seconds. UnitData.xml sets base runner speed to 3 and health to 10. PrisonZealot has 500 health and 9.5 sight.

## Economy

The XML catalog names below refer to Base.SC2Data/GameData in the archive.

* UnitData.xml contains GeneratorLevel00 through GeneratorLevel09, wall1 and its successors, and Turret1 and its successors. The first generator is free. The next three cumulative gas values are 50, 150 and 350. The first wall costs 4 gas and has 25 health. The first turret costs 8 gas and has 20 health.
* BehaviorData.xml and EffectData.xml define one-second generator harvest periods and yields of 1, 2, 4, 8 and upward. WeaponData.xml gives TurretAttack a range of 6 and period of 1. EffectData.xml doubles TurretDamageLevel1 through Level8 from 1 to 128.
* InitDamage grants 5. Sword1 through Sword8 add 2 through 256. The first sword and armor cost 100 each, doubling each tier. Basic boots start at 200. ItemData.xml links armor to damage multipliers from BehaviorData.xml. The first multiplier is 0.87 despite the behavior's name.
* ZealotPeriodicIncome grants one mineral per second. The script's gf_SetDamageofHero sets hit income based on damage, with bonuses for higher time scales. The fatal hit trigger at lines 24926–24951 grants another payment for qualifying targets.
* Victory triggers at lines 23423 and 23516 check surviving players and hero units. The duel uses one living runner and one hunter.

## Command edition

Both supplied maps have the six choices on Probe card 0005 in UnitData.xml. LearnAbilities in GameStrings.txt requires one choice per row. ProbeLearn in AbilData.xml also references Force Field, Psi Shield and Advanced Blink, which do not appear on that card. The game uses the six shown there. Advanced construction uses card 0009. Salvage uses card 0010.

The ability data overrides stale tooltips. TimeWarp has a 72s cooldown and TimeWarpProduction in BehaviorData.xml gives 1.7 speed for 11s. HighSpeed is 1.6. ZeratulBlink has four charges with a 40s recharge and range 6 in EffectData.xml. The standalone game uses a range of 8 for manual prison and 3 for autocast.

The internal rules.minerals field represents gas. Duel.ore tracks trade minerals. The alternate Unity project supplied the reference for the placement guide, turret score bands, mineral pickups and raid alerts. Generators reach level 10, walls 18 and turrets 14. Advanced blueprints allow direct construction. Nightfall keeps its early gas economy and uses deterministic crate locations for LAN. Purchase requirements, trade rates, individual attack and mine rates, salvage refunds, and hunter spells are standalone balance approximations. Miners and hired defenders are stationed at their buildings. Several structures reuse existing meshes. Tint presets represent source skin categories. Team transfers, ranked features, SC2 character skins, independent worker and mercenary movement, and multi-player spirit modes are not ported. LAN requires both players on this version.

