"""Five Little Ducks-style counting song, song take 1 (68.5 s); the 9 s instrumental break before the last verse is
spliced out on the beat grid (beat 0.4996 s)."""
NAME, SUBTITLE, OUT = 'ducks', 'Five Little Ducks', 'ducks/baby_yuyu_five_ducks.mp4'
DUR = 58.5
CUTS = [(40.635, 49.644)]
SLOTS = [(1, 0.0, None, 0.0, 3.9), (2, 0.0, None, 3.9, 7.78), (3, 0.0, 2.2, 7.78, 9.98), (4, 1.5, 2.0, 9.98, 11.98),
         (2, 1.0, None, 11.98, 15.94), (3, 1.5, 2.0, 15.94, 17.96), (5, 0.5, 2.46, 17.96, 20.42),
         (2, 2.0, None, 20.42, 23.98), (5, 1.0, None, 23.98, 27.72), (3, 0.5, 2.3, 27.72, 30.02), (4, 0.0, 1.9, 30.02, 31.92),
         (2, 0.0, None, 31.92, 35.92), (6, 0.0, 2.16, 35.92, 38.08), (6, 2.0, None, 38.08, 41.09), (7, 0.0, None, 41.09, 45.45),
         (5, 1.5, None, 45.45, 48.57), (8, 0.0, None, 48.57, 52.59), (9, 0.0, None, 52.59, 56.0), (10, 0.0, None, 56.0, DUR)]
LYR = [(0.0, 'Five little ducks went out one day,'), (3.9, 'Over the hill to swim and play!'),
       (7.78, 'Mama duck called quack, quack, quack,'), (9.98, 'But only four came waddling back!'),
       (11.98, 'Four little ducks went out one day, over the hill to swim and play!'),
       (15.94, 'Mama duck called quack, quack, quack,'), (17.96, 'But only three came waddling back!'),
       (20.42, 'Three little ducks went out one day, over the hill to swim and play!'),
       (27.72, 'Mama duck called quack, quack, quack,'), (30.02, 'But only two came waddling back!'),
       (31.92, 'Two little ducks went out one day, over the hill to swim and play!'),
       (35.92, 'Mama duck called quack, quack, quack,'), (38.08, 'But only one came waddling back!'),
       (41.09, 'Yuyu and Mama went out one day,'), (45.45, 'Over the hill to swim and play!'),
       (48.57, 'They both called quack, quack, quack,'), (52.59, 'And all five ducks came running back! Yay!'),
       (57.2, ''), (90.0, '')]
RED, YEL, BLU, ORG, GRN, PUR = (238, 48, 62), (255, 205, 30), (38, 140, 245), (255, 140, 30), (58, 196, 78), (160, 72, 222)
FRUITS = [(3.9, 7.78, '5 DUCKS', YEL), (9.98, 15.94, '4 DUCKS', ORG), (17.96, 27.72, '3 DUCKS', GRN),
          (30.02, 35.92, '2 DUCKS', BLU), (38.08, 41.09, '1 DUCK', PUR), (52.59, 56.0, '5 DUCKS!', RED)]
WORDS = [(9.1, 'QUACK!', YEL), (9.68, 'QUACK!', ORG), (17.08, 'QUACK!', YEL), (17.64, 'QUACK!', ORG),
         (29.12, 'QUACK!', YEL), (29.68, 'QUACK!', ORG), (37.08, 'QUACK!', YEL), (37.66, 'QUACK!', ORG),
         (50.03, 'QUACK!', YEL), (50.71, 'QUACK!', ORG), (51.27, 'QUACK!', RED), (56.81, 'YAY!', PUR)]
OVERLAYS = [(57.0, DUR, 'BYE BYE!', 1400, 160)]
SFX = [('sparkle', 3.9, 0.2), ('sparkle', 41.09, 0.2), ('cheer', 52.6, 0.3), ('cheer', 56.7, 0.25)]
TITLE_END = 3.8
