"""School Day (original manners song): bus, please, thank you, sorry, waiting your turn."""
NAME, SUBTITLE, OUT = 'school', 'School Day', 'school/baby_yuyu_school_day.mp4'
DUR = 50.5
CUTS = []
SLOTS = [(1, 0.0, None, 0.0, 3.84), (1, 1.0, None, 3.84, 7.52), (2, 0.0, None, 7.52, 11.76), (3, 0.0, None, 11.76, 16.32),
         (4, 0.0, None, 16.32, 20.12), (5, 0.0, None, 20.12, 23.76), (6, 0.0, None, 23.76, 27.94), (7, 0.0, 2.3, 27.94, 30.2), (12, 2.6, None, 30.2, 32.16),
         (8, 0.0, None, 32.16, 36.08), (9, 0.0, None, 36.08, 39.96), (6, 0.5, None, 39.96, 43.68), (9, 1.5, None, 43.68, 46.18),
         (10, 0.0, None, 46.18, 49.0), (11, 0.0, None, 49.0, DUR)]
LYR = [(0.0, "Hey, Baby Yuyu! It's a school day!"), (3.84, 'Bye bye, Mommy, off I go!'),
       (7.52, 'Good morning, driver! Hello, hello!'),
       (11.76, 'Please sit here, you can have my seat! Being kind is really sweet!'),
       (16.32, 'Hello, teacher, here we are!'), (20.12, "Crayons fell, I'll help my friend!"),
       (23.76, "Thank you, thank you, you're so kind! Helping friends, I never mind!"),
       (27.94, "Wait your turn, one, two, three! There's a turn for you and me!"),
       (32.16, "Oops, I bumped you, I'm so sorry! Let me help you up, don't worry!"),
       (36.08, 'Please and thank you, sorry too!'), (39.96, 'Kind words make a friend for you! Be kind every day!'),
       (43.68, 'Kind friends play the happy way!'), (46.18, 'See you tomorrow, wave goodbye! Yay!'), (49.9, ''), (90.0, '')]
RED, YEL, BLU, ORG, GRN, PUR = (238, 48, 62), (255, 205, 30), (38, 140, 245), (255, 140, 30), (58, 196, 78), (160, 72, 222)
PNK = (255, 105, 170)
FRUITS = [(3.84, 7.52, 'BYE BYE', PNK), (7.52, 11.76, 'HELLO!', YEL), (11.76, 16.32, 'PLEASE', GRN), (16.32, 20.12, 'TEACHER', BLU),
          (20.12, 23.76, 'HELPING', ORG), (23.76, 27.94, 'THANK YOU', RED), (27.94, 32.16, 'WAIT TURN', PUR),
          (32.16, 36.08, 'SORRY', BLU), (36.08, 46.18, 'BE KIND', PNK), (46.18, 49.0, 'SEE YOU!', YEL)]
WORDS = [(9.9, 'HI!', YEL), (14.6, 'SWEET!', GRN), (18.2, 'HELLO!', BLU), (21.6, 'HELP!', ORG), (25.2, 'HUG!', RED),
         (29.3, '1, 2, 3!', PUR), (32.3, 'OOPS!', BLU), (37.6, 'NICE!', PNK), (44.4, 'FRIENDS!', GRN)]
OVERLAYS = [(48.9, DUR, 'YAY!', 1400, 170)]
SFX = [('sparkle', 3.84, 0.2), ('sparkle', 7.52, 0.2), ('sparkle', 11.76, 0.2), ('sparkle', 16.32, 0.2), ('sparkle', 20.12, 0.2),
       ('sparkle', 23.76, 0.2), ('sparkle', 27.94, 0.2), ('sparkle', 32.16, 0.2), ('sparkle', 36.08, 0.2),
       ('cheer', 43.68, 0.25), ('cheer', 48.9, 0.3)]
TITLE_END = 3.6
