"""Eight more suits for the knight: helm, sword, shoulder and cape variants plus a palette. A, B main plates, C dark machinery, T trim, S blade steel:
(colour, rough, edge, soot) = worn metal, (colour, rough, primer, wear, soot, streaks) = paint, ('gloss', colour, rough, edge) = polished; L cape lining, K cape outside: (colour, rough)."""
SKINS=dict(
 Ash=dict(id='Ash',helm='hood',sword='saber',shoulder='tatter',cape='rag',glow=('ff4a08','ffb060'),
  A=('6a645d',.56,'b8aea2',.9),B=('3d3935',.58,'8a8078',.9),C=('171513',.60,'56504a',.8),T=('3d2f28',.44,'7e675c',.8),S=('6e6862',.34,'d8d0c8',.6),L=('4a3428',.92),K=('4a453f',.94)),
 Frost=dict(id='Frost',helm='visor',sword='shard',shoulder='slab',cape='split',glow=('1f9cff','c4f0ff'),gem=.55,
  A=('8fa9bf',.28,'f0faff',.35),B=('3f5a74',.32,'b0d0e8',.4),C=('16202b',.42,'5a7088',.5),T=('9099a1',.18,'b7b7b7',.25),S=('a9c4da',.18,'ffffff',.2),L=('2a6a9c',.80),K=('c2ced8',.86)),
 Phantom=dict(id='Phantom',helm='visor',sword='needle',shoulder='tatter',cape='split',glow=('8a2cff','e2b8ff'),
  A=('gloss','2c2348',.24,'a090d8'),B=('gloss','17122a',.28,'7868b0'),C=('0e0c15',.44,'4a4468',.5),T=('5d5974',.24,'a19bb7',.35),S=('8c88a8',.2,'f0ecff',.25),L=('5a1c9c',.80),K=('15111f',.88)),
 Warlord=dict(id='Warlord',helm='horned',sword='cleaver',shoulder='spike',cape='short',glow=('ff1c06','ff7a48'),
  A=('6e120c',.40,'e08a68',.6),B=('3a3d42',.40,'aab0b8',.7),C=('18191b',.48,'5c6068',.7),T=('775426',.30,'b79b67',.55),S=('8a8d92',.28,'f0f2f4',.45),L=('1a1614',.86),K=('4a2a1c',.90)),
 Obsidian=dict(id='Obsidian',helm='great',sword='mono',shoulder='slab',cape='split',glow=('28ff5a','d0ffb0'),
  A=('gloss','172228',.07,'8fc0b4'),B=('gloss','2a4448',.12,'98d0c0'),C=('gloss','0b0f11',.24,'4a6460'),T=('3e4c4e',.20,'90aca4',.3),S=('6c8488',.14,'e0fff4',.2),L=('0e6a34',.80),K=('12191b',.86)),
 Sovereign=dict(id='Sovereign',helm='great',sword='royal',shoulder='royal',cape='royal',glow=('ff9a10','ffe89a'),
  A=('c9983a',.24,'fff0c0',.35),B=('5c0a18',.32,'e8a070',.4),C=('19161a',.42,'6a6068',.5),T=('a39261',.18,'b7b7b7',.25),S=('d8d4c8',.16,'ffffff',.2),L=('c8962c',.72),K=('6e0a1c',.82)),
 Eclipse=dict(id='Eclipse',helm='kettle',sword='moon',shoulder='royal',cape='royal',glow=('ffc24a','fffbe8'),
  A=('gloss','15182a',.14,'d8c890'),B=('gloss','2c3560',.20,'a0a8d8'),C=('0b0c12',.36,'44485c',.4),T=('958d72',.18,'b7b7b7',.25),S=('d4d0c4',.14,'ffffff',.2),L=('d0a848',.74),K=('12142a',.84)),
 Infinite=dict(id='Infinite',helm='great',sword='star',shoulder='royal',cape='royal',glow=('ff1f6b','ffe6b0'),glow2=('6a3cff','a8e8ff'),
  A=('e4ddd2',.20,'ffffff',.25),B=('gloss','1c1424',.16,'c898d0'),C=('121016',.34,'5a5068',.4),T=('926f30',.16,'b7af95',.25),S=('f0ecf4',.12,'ffffff',.15),L=('b01868',.72),K=('1c1030',.82)),
)
