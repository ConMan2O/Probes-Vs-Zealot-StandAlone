"""Eight more suits for the Zealot: parts plus palette. A, B main plates, C dark plate, L cloth, T trim; (colour, rough, primer, wear, soot, streaks) = paint, (colour, rough, edge, soot) = metal.
gem < 1 dims and facets the blade material into crystal; ('gloss', colour, rough, edge) = polished plate; glow2 = second glow colour, blended along each part."""
SKINS=dict(
 Sovereign=dict(id='Sovereign',helm='crown',shoulder='throne',blade='glaive',back='banner',cloth='royal',leg='spike',glow=('ff8a08','ffe08a'),
  A=('4c0412',.34,'1c0608',.40,.55,.2),B=('141114',.40,'0a090a',.55,.5,.2),C=('19161a',.42,'0b0a0b',.55,.5,.2),L=('5a0614',.84,'1a0707',.0,.65,.4),T=('a8762a',.27,'ffe0a0',.45)),
 Ash=dict(id='Ash',helm='hood',shoulder='tatter',blade='saber',back='pipes',cloth='rag',leg='bare',glow=('ff4a08','ffa050'),
  A=('5d5852',.68,'26221f',1.0,.9,.9),B=('33302d',.70,'171412',1.0,.9,.9),C=('171513',.66,'0b0a09',.8,.7,.5),L=('2c2723',.92,'100e0c',.0,.9,.9),T=('4a3a34',.44,'a08070',.9)),
 Frost=dict(id='Frost',helm='ice',shoulder='glacier',blade='shard',back='ice',cloth='short',leg='spike',glow=('1f9cff','c4f0ff'),gem=.42,
  A=('4d6a80',.36,'1c2a36',.55,.55,.3),B=('223a52',.40,'101a24',.6,.55,.3),C=('161e28',.44,'0b0f14',.6,.5,.2),L=('1c3044',.84,'0c141c',.0,.6,.4),T=('a9bccb',.26,'f0faff',.4)),
 Phantom=dict(id='Phantom',helm='veil',shoulder='wing',blade='needle',back='wisps',cloth='veil',leg='bare',glow=('8a2cff','e2b8ff'),
  A=('gloss','2a2146',.30,'8a7ab8'),B=('gloss','3f3168',.34,'a090d0'),C=('100e16',.48,'07060a',.5,.5,.2),L=('1a1428',.88,'0a0810',.0,.6,.4),T=('6f6a8a',.30,'c8c0ec',.5)),
 Warlord=dict(id='Warlord',helm='bull',shoulder='bastion',blade='cleaver',back='spikes',cloth='mail',leg='slab',glow=('ff1c06','ff7a48'),
  A=('3f4246',.46,'17181a',1.0,.8,.6),B=('520d08',.48,'1c0b0a',.9,.8,.6),C=('1d1e20',.50,'0c0c0d',.9,.7,.5),L=('2a2420',.80,'0f0d0b',.2,.8,.6),T=('8a6430',.36,'dcb878',.75)),
 Eclipse=dict(id='Eclipse',helm='halo',shoulder='moon',blade='crescent',back='arcs',cloth='royal',leg='round',glow=('ffc24a','fffbe8'),
  A=('gloss','14161f',.18,'b8a878'),B=('gloss','2a3150',.26,'8c94b8'),C=('0b0c10',.36,'050506',.4,.4,.1),L=('12131e',.82,'08080c',.0,.5,.3),T=('c9c2ae',.22,'ffffff',.3)),
 Obsidian=dict(id='Obsidian',helm='prow',shoulder='block',blade='monolith',back='slabs',cloth='none',leg='slab',glow=('28ff5a','d0ffb0'),
  A=('gloss','141b20',.08,'7fa8a0'),B=('gloss','22363a',.14,'88b8a8'),C=('gloss','0c1012',.24,'4a6460'),L=('0e1214',.8,'060808',.0,.5,.3),T=('4d5a60',.24,'b8d0d8',.4)),
 Infinite=dict(id='Infinite',helm='infinite',shoulder='infinite',blade='infinite',back='infinite',cloth='veil',leg='infinite',glow=('ff1f6b','ffe6b0'),glow2=('6a3cff','a8e8ff'),
  A=('99918a',.24,'3a342c',.30,.40,.15),B=('17131d',.28,'08070a',.4,.4,.1),C=('121016',.34,'070608',.4,.4,.1),L=('3a0a2e',.80,'120410',.0,.5,.3),T=('c08a34',.20,'fff0c0',.3)),
)
