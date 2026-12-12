"""If You're Happy-style action song (When you're happy, happy, happy), song take 0 (54.1 s, 123 BPM)."""
NAME, SUBTITLE, OUT = 'happy', "When You're Happy", 'happy/baby_yuyu_happy_clap.mp4'
DUR = 53.5
CUTS = []
SLOTS = [(1, 0.0, None, 0.0, 4.3), (2, 0.0, None, 4.3, 8.2), (6, 0.0, None, 8.2, 12.16), (3, 0.0, None, 12.16, 16.12),
         (4, 0.0, None, 16.12, 20.2), (5, 0.0, None, 20.2, 24.14), (6, 1.0, None, 24.14, 27.98), (4, 1.0, None, 27.98, 32.22),
         (7, 0.0, None, 32.22, 36.32), (8, 0.0, None, 36.32, 40.18), (9, 0.0, None, 40.18, 44.16), (8, 1.0, None, 44.16, 48.14),
         (10, 0.0, None, 48.14, DUR)]
L1, L2, L3 = "When you're happy, happy, happy, clap your hands!", "When you're happy, happy, happy, stomp your feet!", \
    "When you're happy, happy, happy, say hooray!"
SM = "When you're happy like Yuyu, give a smile, yes you do!"
LYR = [(0.0, L1), (4.3, L1), (8.2, SM), (12.16, L1), (16.12, L2), (20.2, L2), (24.14, SM), (27.98, L2),
       (32.22, L3), (36.32, L3), (40.18, SM), (44.16, L3), (48.14, SM), (52.2, ''), (90.0, '')]
RED, YEL, BLU, ORG, GRN, PUR = (238, 48, 62), (255, 205, 30), (38, 140, 245), (255, 140, 30), (58, 196, 78), (160, 72, 222)
FRUITS = [(4.3, 16.12, 'CLAP HANDS', RED), (16.12, 32.22, 'STOMP FEET', BLU), (32.22, 48.14, 'HOORAY!', PUR)]
WORDS = [(2.4, 'CLAP!', RED), (6.32, 'CLAP!', ORG), (14.32, 'CLAP!', RED),
         (18.3, 'STOMP!', BLU), (22.3, 'STOMP!', GRN), (30.36, 'STOMP!', BLU),
         (34.36, 'HOORAY!', PUR), (38.36, 'HOORAY!', ORG), (46.38, 'HOORAY!', PUR),
         (10.78, 'SMILE!', YEL), (26.8, 'SMILE!', YEL), (42.78, 'SMILE!', YEL), (50.8, 'SMILE!', YEL)]
OVERLAYS = [(52.0, DUR, 'BYE BYE!', 1400, 160)]
SFX = [('sparkle', 4.3, 0.2), ('sparkle', 16.12, 0.2), ('cheer', 34.3, 0.25), ('cheer', 46.3, 0.25), ('cheer', 51.8, 0.25)]
TITLE_END = 4.1
