"""Early to Bed (original bedtime song): milk, teeth, pajamas, story, sleep, good morning."""
NAME, SUBTITLE, OUT = 'sleep', 'Early to Bed', 'sleep/baby_yuyu_early_to_bed.mp4'
DUR = 54.4
CUTS = []
SLOTS = [(1, 0.0, None, 0.0, 5.0), (2, 0.0, None, 5.0, 9.52), (3, 0.0, None, 9.52, 12.54), (4, 0.0, None, 12.54, 17.86),
         (5, 0.0, None, 17.86, 21.6), (5, 1.5, None, 21.6, 24.72), (6, 0.0, None, 24.72, 28.4), (7, 0.0, None, 28.4, 31.48),
         (8, 0.0, None, 31.48, 34.1), (9, 0.0, None, 34.1, 38.46), (10, 0.0, None, 38.46, 42.12), (9, 1.0, None, 42.12, 45.04),
         (11, 0.0, None, 45.04, 48.86), (12, 0.0, None, 48.86, DUR)]
LYR = [(0.0, "The sun goes down, the sky is pink, it's time for bed, what do you think?"),
       (5.0, 'Drink my milk, yum, yum, yum! Warm and yummy in my tum!'), (9.52, 'Brush, brush, brush my teeth!'),
       (12.54, 'Wash my face, splash, splash, splash! Clean and fresh in a flash!'),
       (17.86, 'Put on my pajamas, one, two, three! Cozy, cozy, just for me!'),
       (24.72, 'Tidy toys, in the box they go!'), (28.4, 'Read a story, nice and slow!'),
       (31.48, 'Hug my teddy, snuggle tight!'), (34.1, "Close my eyes, it's time, good night!"),
       (38.46, 'Early to bed, sleep so deep!'), (42.12, 'Sweet dreams, little one, sleep!'),
       (45.04, 'Good morning, sun! I feel so strong!'), (48.86, 'Sleeping early all night long! Yay!'), (53.8, ''), (90.0, '')]
RED, YEL, BLU, ORG, GRN, PUR = (238, 48, 62), (255, 205, 30), (38, 140, 245), (255, 140, 30), (58, 196, 78), (160, 72, 222)
PNK, NAV = (255, 105, 170), (90, 110, 230)
FRUITS = [(5.0, 9.52, 'MILK', ORG), (9.52, 12.54, 'BRUSH', BLU), (12.54, 17.86, 'WASH', GRN), (17.86, 24.72, 'PAJAMAS', NAV),
          (24.72, 28.4, 'TIDY UP', PUR), (28.4, 31.48, 'STORY', RED), (31.48, 34.1, 'TEDDY', ORG), (34.1, 38.46, 'SLEEP', NAV),
          (38.46, 45.04, 'DREAMS', PUR), (45.04, 48.86, 'MORNING!', YEL)]
WORDS = [(6.2, 'YUM YUM!', ORG), (10.6, 'BRUSH!', BLU), (14.6, 'SPLASH!', GRN), (20.4, '1, 2, 3!', NAV), (26.6, 'TIDY!', PUR),
         (32.6, 'HUG!', PNK), (36.8, 'SHHH!', NAV), (40.6, 'ZZZ...', PUR), (47.0, 'STRONG!', YEL)]
OVERLAYS = [(52.6, DUR, 'YAY!', 1400, 170)]
SFX = [('sparkle', 5.0, 0.2), ('sparkle', 9.52, 0.2), ('sparkle', 12.54, 0.2), ('sparkle', 17.86, 0.2), ('sparkle', 24.72, 0.2),
       ('sparkle', 28.4, 0.2), ('sparkle', 31.48, 0.2), ('sparkle', 38.46, 0.15), ('cheer', 45.04, 0.25), ('cheer', 52.6, 0.3)]
TITLE_END = 4.5
