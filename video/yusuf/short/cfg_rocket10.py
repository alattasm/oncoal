"""Count to 10 Rocket (space series ep.1, original counting song)."""
NAME, SUBTITLE, OUT = 'rocket10', 'Count to 10 Rocket', 'rocket10/baby_yuyu_count_to_10_rocket.mp4'
DUR = 35.8
CUTS = []
SLOTS = [(1, 0.0, None, 0.0, 4.16), (2, 0.0, None, 4.16, 8.64), (3, 0.0, None, 8.64, 12.18), (4, 0.5, None, 12.18, 14.32),
         (5, 0.5, None, 14.32, 16.48), (6, 0.0, None, 16.48, 20.36), (7, 0.0, None, 20.36, 24.12), (8, 0.0, None, 24.12, 27.7),
         (1, 0.5, None, 27.7, 31.4), (8, 1.0, None, 31.4, DUR)]
LYR = [(0.0, "Hello, Baby Yuyu, let's go to the stars!"), (4.16, 'One, two, helmet on, woo hoo!'),
       (8.64, 'Three, four, open up the door!'), (12.18, 'Five, six, seatbelt, click, click!'),
       (14.32, 'Seven, eight, press the buttons, great!'), (16.48, 'Nine, ten, here we go, my friend!'),
       (20.36, 'Up we go, up so high!'), (24.12, 'Flying to the stars in the sky!'),
       (27.7, 'Count with Yuyu, one to ten!'), (32.06, "Let's go again! Yay!"), (35.4, ''), (90.0, '')]
RED, YEL, BLU, ORG, GRN, PUR = (238, 48, 62), (255, 205, 30), (38, 140, 245), (255, 140, 30), (58, 196, 78), (160, 72, 222)
PNK = (255, 105, 170)
FRUITS = [(4.16, 8.64, '1  2', RED), (8.64, 12.18, '3  4', ORG), (12.18, 14.32, '5  6', YEL), (14.32, 16.48, '7  8', GRN),
          (16.48, 20.36, '9  10', BLU), (20.36, 24.12, 'UP UP!', PUR), (24.12, 27.7, 'STARS!', YEL), (27.7, 32.06, '1 TO 10!', PNK)]
WORDS = [(7.0, 'WOO HOO!', RED), (10.9, 'OPEN!', ORG), (13.6, 'CLICK!', YEL), (15.5, 'PRESS!', GRN), (21.4, 'WHOOSH!', PUR),
         (25.6, 'TWINKLE!', YEL)]
OVERLAYS = [(33.6, DUR, 'YAY!', 1400, 170)]
SFX = [('sparkle', 4.16, 0.2), ('sparkle', 8.64, 0.2), ('sparkle', 12.18, 0.2), ('sparkle', 14.32, 0.2), ('sparkle', 16.48, 0.2),
       ('cheer', 20.36, 0.25), ('sparkle', 24.12, 0.2), ('cheer', 33.6, 0.3)]
TITLE_END = 2.6
