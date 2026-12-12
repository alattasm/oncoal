"""Twinkle-style star song, take 'wonder' (63.5 s): the chorus line is now "Yuyu wonders what you are!" (close to the
original meaning), replacing "Yuyu loves you, yes you are!"."""
NAME, SUBTITLE, OUT = 'star', 'Twinkle Twinkle Shiny Star', 'star/baby_yuyu_twinkle_star.mp4'
DUR = 61.5
CUTS = []
SLOTS = [(1, 0.0, None, 0.0, 5.18), (2, 0.0, None, 5.18, 9.84), (1, 1.5, None, 9.84, 14.66), (5, 0.0, None, 14.66, 19.42),
         (3, 0.0, None, 19.42, 24.34), (7, 0.0, None, 24.34, 27.94), (8, 0.0, None, 27.94, 31.3), (2, 1.5, None, 31.3, 34.7),
         (6, 0.0, None, 34.7, 37.62), (9, 0.0, None, 37.62, 41.06), (3, 1.0, None, 41.06, 45.96), (7, 1.0, None, 45.96, 48.94),
         (3, 1.5, None, 48.94, 52.2), (9, 1.0, None, 52.2, 55.58), (10, 0.0, None, 55.58, DUR)]
LYR = [(0.0, 'Twinkle, twinkle, shiny star,'), (5.18, 'Yuyu wonders what you are!'),
       (9.84, 'Shining bright up in the sky,'), (14.66, 'Like a diamond way up high!'),
       (19.42, 'Twinkle, twinkle, shiny star,'), (24.34, 'Yuyu wonders what you are!'),
       (27.94, 'When the sun goes down to sleep,'), (34.7, 'Little stars shine so bright,'),
       (37.62, 'Twinkle, twinkle, all the night!'), (41.06, 'Twinkle, twinkle, shiny star,'),
       (45.96, 'Yuyu wonders what you are!'), (48.94, 'Twinkle, twinkle, shiny star,'),
       (55.58, 'Yuyu wonders what you are!'), (59.0, ''), (90.0, '')]
YEL, BLU, ORG, PUR = (255, 205, 30), (38, 140, 245), (255, 140, 30), (160, 72, 222)
FRUITS = [(9.84, 14.66, 'UP HIGH', BLU), (14.66, 19.42, 'DIAMOND', PUR), (34.7, 37.62, 'LITTLE STARS', YEL), (37.62, 41.06, 'ALL NIGHT', BLU)]
WORDS = [(19.42, 'TWINKLE!', YEL), (20.5, 'TWINKLE!', ORG), (37.62, 'TWINKLE!', YEL), (38.3, 'TWINKLE!', ORG),
         (41.06, 'TWINKLE!', YEL), (42.26, 'TWINKLE!', ORG), (48.94, 'TWINKLE!', YEL), (51.88, 'TWINKLE!', ORG)]
OVERLAYS = [(5.6, 9.6, 'WHAT ARE YOU?', 330, 120), (58.4, DUR, 'GOOD NIGHT!', 1400, 150)]
SFX = [('sparkle', 5.18, 0.2), ('sparkle', 14.66, 0.25), ('sparkle', 34.7, 0.25), ('sparkle', 48.94, 0.2), ('sparkle', 58.4, 0.2)]
TITLE_END = 4.9
