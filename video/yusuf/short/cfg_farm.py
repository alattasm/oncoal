"""Old MacDonald-style farm song (Yuyu has a happy farm), song take 1 (61.8 s, 117 BPM, cow/duck/sheep/pig)."""
NAME, SUBTITLE, OUT = 'farm', "Yuyu's Happy Farm", 'farm/baby_yuyu_happy_farm.mp4'
DUR = 61.0
CUTS = []
SLOTS = [(1, 0.0, None, 0.0, 4.9), (3, 0.0, None, 4.9, 8.8), (4, 0.0, None, 8.8, 12.7), (2, 0.0, None, 12.7, 16.7),
         (8, 0.0, None, 16.7, 20.8), (10, 0.0, None, 20.8, 24.1), (8, 1.5, None, 24.1, 28.3), (2, 1.0, None, 28.3, 32.8),
         (6, 0.0, None, 32.8, 37.0), (8, 0.5, None, 37.0, 40.7), (6, 1.0, None, 40.7, 44.3), (9, 0.0, None, 44.3, 48.7),
         (7, 0.0, None, 48.7, 52.4), (7, 1.0, None, 52.4, 56.3), (10, 0.0, None, 56.3, DUR)]
LYR = [(0.0, 'Yuyu has a happy farm, E-I-E-I-O!'), (4.9, 'On his farm there lives a cow, E-I-E-I-O!'),
       (8.88, 'Moo moo this way, moo moo that way,'), (12.76, 'Moo moo here, moo moo there, E-I-E-I-O!'),
       (16.72, 'On his farm there lives a duck, E-I-E-I-O!'), (20.9, 'Quack quack this way, quack quack that way,'),
       (24.14, 'Quack quack here, quack quack there, quack quack all around!'), (28.34, 'Yuyu has a happy farm, E-I-E-I-O!'),
       (32.82, 'On his farm there lives a sheep, E-I-E-I-O!'), (37.12, 'Baa baa this way, baa baa that way,'),
       (40.76, 'Baa baa here, baa baa there, baa baa all around!'), (44.32, 'Yuyu has a happy farm, E-I-E-I-O!'),
       (48.74, 'On his farm there lives a pig, E-I-E-I-O!'), (52.46, 'Oink oink this way, oink oink that way,'),
       (56.36, 'Yuyu has a happy farm! Yay!'), (60.3, ''), (90.0, '')]
RED, YEL, BLU, ORG, GRN, PUR, PNK, BRN = (238, 48, 62), (255, 205, 30), (38, 140, 245), (255, 140, 30), (58, 196, 78), (160, 72, 222), (255, 110, 170), (150, 95, 50)
FRUITS = [(4.9, 16.7, 'COW', BRN), (16.7, 28.3, 'DUCK', YEL), (32.8, 44.3, 'SHEEP', BLU), (48.7, 56.3, 'PIG', PNK)]
WORDS = [(8.88, 'MOO!', BRN), (10.72, 'MOO!', BRN), (12.76, 'MOO!', BRN), (13.72, 'MOO!', BRN),
         (20.9, 'QUACK!', YEL), (22.6, 'QUACK!', ORG), (24.14, 'QUACK!', YEL), (25.54, 'QUACK!', ORG), (26.68, 'QUACK!', YEL),
         (37.12, 'BAA!', BLU), (38.7, 'BAA!', PUR), (40.76, 'BAA!', BLU), (41.66, 'BAA!', PUR), (42.72, 'BAA!', BLU),
         (52.46, 'OINK!', PNK), (54.76, 'OINK!', PNK), (59.84, 'YAY!', PUR)]
EIEIO = [2.64, 6.74, 14.7, 18.72, 31.04, 34.66, 46.6, 50.62]
OVERLAYS = [(t, t + 1.7, 'E-I-E-I-O!', 1380, 140) for t in EIEIO] + [(57.0, DUR, 'BYE BYE!', 1400, 160)]
SFX = [('sparkle', 4.9, 0.2), ('sparkle', 16.7, 0.2), ('sparkle', 32.8, 0.2), ('sparkle', 48.7, 0.2), ('cheer', 59.7, 0.3)]
TITLE_END = 4.6
