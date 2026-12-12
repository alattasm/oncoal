"""Block Bridge song (old English bridge-game folk tune), song take 0 (68.7 s, 123 BPM)."""
NAME, SUBTITLE, OUT = 'bridge', "Yuyu's Block Bridge", 'bridge/baby_yuyu_block_bridge.mp4'
DUR = 67.5
CUTS = []
# scene 9 shows other children instead of Yuyu, so it is not used
SLOTS = [(1, 0.0, None, 0.0, 4.0), (4, 0.0, None, 4.0, 8.0), (7, 0.0, None, 8.0, 12.4), (2, 0.0, None, 12.4, 16.4),
         (5, 0.0, None, 16.4, 20.4), (1, 1.0, None, 20.4, 23.4), (6, 0.0, None, 23.4, 27.4), (3, 0.0, None, 27.4, 31.4),
         (2, 0.0, None, 31.4, 35.4), (4, 0.0, None, 35.4, 39.4), (7, 0.0, None, 39.4, 43.4), (7, 1.8, None, 43.4, 45.6),
         (4, 2.0, None, 45.6, 47.6), (8, 0.0, None, 47.6, 51.6), (6, 0.0, None, 51.6, 55.6), (8, 1.0, None, 55.6, 58.4),
         (10, 0.0, None, 58.4, 62.4), (3, 2.0, None, 62.4, 64.4), (10, 1.0, None, 64.4, DUR)]
V1, V1b = "Yuyu's blocks go tumble down, tumble down, tumble down!", "Yuyu's blocks go tumble down... Oops! Oh no!"
V2, V2b = "Build it up with blocks so bright, blocks so bright!", "Build it up with blocks so bright... Up we go!"
V3, V3b = "Red and blue and yellow too, yellow too!", "Red and blue and yellow too... Up we go!"
V4, V4b = "Wobble, wobble, tumble down, tumble down!", "Wobble, wobble, tumble down... Oops! Oh no!"
V5, V5b = "Hold it up with helping hands, helping hands!", "Hold it up with helping hands... Friends, let's go!"
V6, V6b = "Look, our bridge is standing tall, standing tall!", "Look, our bridge is standing tall... Hooray! Yay!"
LYR = [(0.0, V1), (6.6, V1b), (12.7, V2), (18.6, V2b), (23.4, V3), (31.4, V3b), (36.8, V4), (42.6, V4b),
       (48.1, V5), (52.6, V5b), (58.4, V6), (62.5, V6b), (66.4, ''), (90.0, '')]
RED, YEL, BLU, ORG, GRN, PUR = (238, 48, 62), (255, 205, 30), (38, 140, 245), (255, 140, 30), (58, 196, 78), (160, 72, 222)
FRUITS = [(12.4, 23.4, 'BUILD IT UP', ORG), (23.4, 35.4, 'COLORS!', BLU), (47.6, 58.4, 'HELPING HANDS', GRN),
          (58.4, 66.4, 'STANDING TALL', PUR)]
WORDS = [(3.1, 'TUMBLE!', ORG), (10.6, 'OOPS!', RED), (21.0, 'UP WE GO!', GRN), (23.6, 'RED!', RED), (25.6, 'BLUE!', BLU),
         (26.6, 'YELLOW!', YEL), (39.1, 'TUMBLE!', ORG), (44.8, 'OOPS!', RED), (56.1, "LET'S GO!", GRN),
         (64.5, 'HOORAY!', PUR)]
OVERLAYS = [(65.6, DUR, 'YAY!', 1400, 170)]
SFX = [('sparkle', 12.4, 0.2), ('sparkle', 23.5, 0.2), ('sparkle', 47.6, 0.2), ('cheer', 20.6, 0.2), ('cheer', 64.4, 0.3)]
TITLE_END = 4.0
