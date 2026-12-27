import sys

import cv2
import numpy as np
import pygame

VIDEO_PATH = "inuu_eye.mp4"
COLS = 150      # chaudai mein kitne dots
SLOW = 3        # 1 = normal, 3 = teen guna slow
EDGE = 1.4      # outline kitni ubhre
TOP, BOTTOM = 0.21, 0.82  # video ka kaunsa hissa dikhe (naak kaatne ke liye)

if sys.platform == "win32":  # Windows scaling se window dhundhli na ho
    import ctypes
    ctypes.windll.user32.SetProcessDPIAware()

cap = cv2.VideoCapture(VIDEO_PATH)
frames = []
while True:
    ret, frame = cap.read()
    if not ret:
        break
    hh = frame.shape[0]
    frames.append(frame[int(hh * TOP):int(hh * BOTTOM)])
cap.release()
if not frames:
    sys.exit("Video nahi khuli. inuu_eye.mp4 isi folder mein rakho.")
frames += frames[::-1]  # seedha, phir ulta: loop smooth

h, w = frames[0].shape[:2]
ROWS = round(COLS * h / w)

pygame.init()
# 9:16 (reel / phone) window, laptop screen mein poori aa jaye
win_h = min(960, pygame.display.Info().current_h - 120)
win_w = win_h * 9 // 16
screen = pygame.display.set_mode((win_w, win_h))
pygame.display.set_caption("ASCII Eyes")
CELL = 18       # andar bada banake chhota karte hain: dots saaf
big = pygame.Surface((COLS * CELL, ROWS * CELL))
video_h = round(win_w * h / w)
clock = pygame.time.Clock()

running = True
step = 0
while running:
    for event in pygame.event.get():
        if event.type == pygame.QUIT:
            running = False
        if event.type == pygame.KEYDOWN and event.key == pygame.K_ESCAPE:
            running = False

    i, part = divmod(step, SLOW)
    frame = cv2.addWeighted(frames[i % len(frames)], 1 - part / SLOW,
                            frames[(i + 1) % len(frames)], part / SLOW, 0)
    small = cv2.resize(frame, (COLS, ROWS), interpolation=cv2.INTER_AREA)
    lum = cv2.cvtColor(small, cv2.COLOR_BGR2GRAY).astype(np.float32)
    sharp = lum + EDGE * (lum - cv2.blur(lum, (9, 9)))
    lo, hi = np.percentile(lum, (5, 95))
    t = np.clip((sharp - lo) / max(hi - lo, 1), 0, 1)
    k = (40 + 215 * t) / np.maximum(lum, 1)  # roshni, asli colour ke saath
    rgb = np.clip(small[:, :, ::-1] * k[:, :, None], 0, 255).astype(np.uint8)

    big.fill((0, 0, 0))
    for y, x in zip(*np.where(t > 0.12)):
        center = ((int(x) + 0.5) * CELL, (int(y) + 0.5) * CELL)
        pygame.draw.circle(big, tuple(map(int, rgb[y, x])), center,
                           CELL * (0.18 + 0.3 * float(t[y, x])))

    screen.fill((0, 0, 0))
    screen.blit(pygame.transform.smoothscale(big, (win_w, video_h)),
                (0, (win_h - video_h) // 2))
    pygame.display.flip()
    clock.tick(30)
    step += 1

pygame.quit()
