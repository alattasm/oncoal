"""Yuyu Counts & Adds (original math song): fruit addition, take-away with the puppy."""
NAME, SUBTITLE, OUT = 'math', 'Yuyu Counts & Adds', 'math/baby_yuyu_math_fun.mp4'
DUR = 55.4
CUTS = []
SLOTS = [(1, 0.0, None, 0.0, 4.06), (2, 0.0, None, 4.06, 8.08), (2, 1.8, None, 8.08, 10.14), (10, 0.0, 3.0, 10.14, 13.14),
         (3, 0.0, None, 13.14, 17.0), (3, 1.6, None, 17.0, 20.52), (4, 0.0, None, 20.52, 24.0), (5, 0.0, None, 24.0, 27.6),
         (6, 0.0, None, 27.6, 31.34), (7, 0.0, None, 31.34, 36.08), (8, 0.0, None, 36.08, 38.7), (9, 0.0, None, 38.7, 42.28),
         (10, 1.0, None, 42.28, 46.2), (11, 0.0, None, 46.2, 50.26), (12, 0.0, None, 50.26, DUR)]
LYR = [(0.0, "Hey, Baby Yuyu! Let's count and play!"), (4.06, 'One red apple, add one more!'),
       (8.08, 'One plus one makes two!'), (10.14, 'Yummy, yummy, two for two!'),
       (13.14, 'Two bananas, add one more!'), (16.02, 'Two plus one makes three!'), (18.08, 'One, two, three, count with me!'),
       (20.52, 'Two strawberries, add two more!'), (23.96, 'Two plus two makes four!'), (26.02, "Let's count more and more!"),
       (27.6, 'Three cookies on the plate, puppy takes one, oh no!'), (32.1, 'Three take away one makes two!'),
       (34.14, 'Silly puppy, I see you!'), (36.08, 'Five purple grapes, munch, munch!'), (38.08, 'Five take away two, three left!'),
       (40.08, 'Plus means more!'), (42.28, 'Minus means less!'), (44.36, 'Math is fun! Yes, yes, yes!'),
       (48.08, 'Plus means more!'), (50.26, 'Minus means less!'), (52.18, 'Count with Yuyu! Yes! Yay!'), (54.8, ''), (90.0, '')]
RED, YEL, BLU, ORG, GRN, PUR = (238, 48, 62), (255, 205, 30), (38, 140, 245), (255, 140, 30), (58, 196, 78), (160, 72, 222)
FRUITS = [(4.06, 13.14, '1 + 1 = 2', RED), (13.14, 20.52, '2 + 1 = 3', YEL), (20.52, 27.6, '2 + 2 = 4', RED),
          (27.6, 36.08, '3 - 1 = 2', ORG), (36.08, 40.08, '5 - 2 = 3', PUR), (40.08, 42.28, '+ MORE', GRN),
          (42.28, 44.36, '- LESS', RED), (44.36, 48.08, 'MATH IS FUN!', BLU), (48.08, 50.26, '+ MORE', GRN),
          (50.26, 52.18, '- LESS', RED)]
WORDS = [(10.8, 'YUMMY!', RED), (17.6, 'THREE!', YEL), (25.6, 'FOUR!', RED), (31.4, 'OH NO!', ORG), (37.4, 'MUNCH!', PUR),
         (39.8, 'THREE!', PUR), (46.2, 'YES!', BLU)]
OVERLAYS = [(53.6, DUR, 'YAY!', 1400, 170)]
SFX = [('sparkle', 4.06, 0.2), ('sparkle', 8.08, 0.2), ('sparkle', 13.14, 0.2), ('sparkle', 16.02, 0.2), ('sparkle', 20.52, 0.2),
       ('sparkle', 23.96, 0.2), ('sparkle', 27.6, 0.2), ('sparkle', 32.1, 0.2), ('sparkle', 36.08, 0.2), ('sparkle', 38.08, 0.2),
       ('cheer', 44.36, 0.25), ('cheer', 53.6, 0.3)]
TITLE_END = 3.8
