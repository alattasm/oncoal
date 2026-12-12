"""Twinkle-style star song (Yuyu loves you), song take 0 (63.7 s, gentle lullaby pop)."""
NAME, SUBTITLE, OUT = 'star', 'Twinkle Twinkle Shiny Star', 'star/baby_yuyu_twinkle_star.mp4'
DUR = 61.0
CUTS = []
SLOTS = [(1, 0.0, None, 0.0, 4.3), (2, 0.0, None, 4.3, 8.0), (3, 0.0, None, 8.0, 11.8), (1, 1.5, None, 11.8, 15.7),
         (5, 0.0, None, 15.7, 19.5), (3, 1.0, None, 19.5, 23.6), (7, 0.0, None, 23.6, 27.5), (2, 1.5, None, 27.5, 30.3),
         (8, 0.0, None, 30.3, 35.4), (6, 0.0, None, 35.4, 38.9), (7, 1.0, None, 38.9, 42.8), (9, 0.0, None, 42.8, 46.8),
         (8, 2.0, None, 46.8, 50.3), (3, 1.5, None, 50.3, 55.3), (10, 0.0, None, 55.3, DUR)]
LYR = [(0.0, 'Twinkle, twinkle, shiny star,'), (4.3, 'Yuyu loves you, yes you are!'), (7.9, ''),
       (11.84, 'Shining bright up in the sky,'), (15.74, 'Like a diamond way up high!'),
       (19.5, 'Twinkle, twinkle, shiny star,'), (23.64, 'Yuyu loves you, yes you are!'), (27.3, ''),
       (30.34, 'When the sun goes down to sleep,'), (35.4, 'Little stars begin to peep,'),
       (38.92, 'Shine your little light so bright,'), (42.8, 'Twinkle, twinkle, all the night!'), (46.8, ''),
       (50.26, 'Twinkle, twinkle, shiny star,'), (55.28, 'Yuyu loves you, yes you are!'), (59.6, ''), (90.0, '')]
YEL, BLU, ORG, PUR = (255, 205, 30), (38, 140, 245), (255, 140, 30), (160, 72, 222)
FRUITS = [(11.84, 15.7, 'UP HIGH', BLU), (15.74, 19.5, 'DIAMOND', PUR), (35.4, 38.9, 'LITTLE STARS', YEL), (42.8, 46.8, 'ALL NIGHT', BLU)]
WORDS = [(19.5, 'TWINKLE!', YEL), (20.42, 'TWINKLE!', ORG), (42.8, 'TWINKLE!', YEL), (43.96, 'TWINKLE!', ORG),
         (50.26, 'TWINKLE!', YEL), (51.72, 'TWINKLE!', ORG)]
OVERLAYS = [(5.0, 7.8, 'I LOVE YOU STAR', 330, 110), (57.6, DUR, 'GOOD NIGHT!', 1400, 150)]
SFX = [('sparkle', 4.3, 0.2), ('sparkle', 15.7, 0.25), ('sparkle', 35.4, 0.25), ('sparkle', 50.3, 0.2), ('sparkle', 57.6, 0.2)]
TITLE_END = 4.2
