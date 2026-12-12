"""Old MacDonald-style farm song (Yuyu has a happy farm), horse version (pig replaced by a horse at the user's request).
Song take horse_1 (61.6 s, 117 BPM, cow/duck/sheep/horse). Scenes 11-14 are standalone clips without the pig:
11 pony at the fence, 12 Yuyu pets the pony, 13 group dance (cow, duck, sheep, pony), 14 group goodbye."""
NAME, SUBTITLE, OUT = 'farm', "Yuyu's Happy Farm", 'farm/baby_yuyu_happy_farm.mp4'
DUR = 61.6
CUTS = []
SLOTS = [(1, 0.0, None, 0.0, 4.04), (3, 0.0, None, 4.04, 8.6), (4, 0.0, None, 8.6, 12.4), (2, 0.0, None, 12.4, 16.58),
         (13, 0.0, None, 16.58, 20.6), (13, 1.0, None, 20.6, 24.4), (13, 0.5, None, 24.4, 28.38), (9, 0.0, None, 28.38, 32.54),
         (6, 0.0, None, 32.54, 36.66), (6, 1.0, None, 36.66, 40.48), (13, 2.0, None, 40.48, 44.3), (2, 1.0, None, 44.3, 48.54),
         (11, 0.0, None, 48.54, 52.66), (12, 0.0, None, 52.66, 56.36), (14, 0.0, None, 56.36, DUR)]
LYR = [(0.0, 'Yuyu has a happy farm, E-I-E-I-O!'), (4.04, 'On his farm there lives a cow, E-I-E-I-O!'),
       (8.62, 'Moo moo here, moo moo there, moo moo all around!'), (12.42, 'Yuyu has a happy farm, E-I-E-I-O!'),
       (16.58, 'On his farm there lives a duck, E-I-E-I-O!'), (20.62, 'Quack quack this way, quack quack that way,'),
       (24.42, 'Quack quack here, quack quack there, quack quack all around!'), (28.38, 'Yuyu has a happy farm, E-I-E-I-O!'),
       (32.54, 'On his farm there lives a sheep, E-I-E-I-O!'), (36.66, 'Baa baa this way, baa baa that way,'),
       (40.48, 'Baa baa here, baa baa there, baa baa all around!'), (44.3, 'Yuyu has a happy farm, E-I-E-I-O!'),
       (48.54, 'On his farm there lives a horse, E-I-E-I-O!'), (52.66, 'Neigh neigh here, neigh neigh there, neigh neigh all around!'),
       (56.36, 'Yuyu has a happy farm, E-I-E-I-O!'), (60.4, ''), (90.0, '')]
RED, YEL, BLU, ORG, GRN, PUR, BRN = (238, 48, 62), (255, 205, 30), (38, 140, 245), (255, 140, 30), (58, 196, 78), (160, 72, 222), (150, 95, 50)
FRUITS = [(4.04, 12.4, 'COW', BRN), (16.58, 28.38, 'DUCK', YEL), (32.54, 44.3, 'SHEEP', BLU), (48.54, 56.36, 'HORSE', ORG)]
WORDS = [(8.62, 'MOO!', BRN), (9.62, 'MOO!', BRN), (10.62, 'MOO!', BRN),
         (20.62, 'QUACK!', YEL), (22.42, 'QUACK!', ORG), (24.42, 'QUACK!', YEL), (25.54, 'QUACK!', ORG), (26.6, 'QUACK!', YEL),
         (36.66, 'BAA!', BLU), (38.48, 'BAA!', PUR), (40.48, 'BAA!', BLU), (41.62, 'BAA!', PUR), (42.62, 'BAA!', BLU),
         (52.66, 'NEIGH!', ORG), (53.58, 'NEIGH!', BRN), (54.6, 'NEIGH!', ORG)]
EIEIO = [2.16, 6.12, 14.64, 18.56, 30.66, 34.52, 46.62, 50.62, 58.62]
OVERLAYS = [(t, t + 1.7, 'E-I-E-I-O!', 1380, 140) for t in EIEIO] + [(60.3, DUR, 'BYE BYE!', 1400, 160)]
SFX = [('sparkle', 4.04, 0.2), ('sparkle', 16.58, 0.2), ('sparkle', 32.54, 0.2), ('sparkle', 48.54, 0.2), ('cheer', 59.8, 0.3)]
TITLE_END = 3.9
