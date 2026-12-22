import pygame, sys
from geometry import Point, Segment, Rect
from clip_segments import sutherland_cohen, liang_barsky
from clip_polygons import clip_segment_by_convex, weiler_atherton

W, H, PAD = 1000, 700, 60


def to_screen(p, s, ox, oy):
    return int(ox + p.x * s), int(oy - p.y * s)


def main(path):
    pygame.init()
    screen = pygame.display.set_mode((W, H))
    pygame.display.set_caption("Lab 5 — Clipping")
    font = pygame.font.SysFont("consolas", 16)
    clock = pygame.time.Clock()

    with open(path) as f:
        tok = f.read().split()
    n = int(tok[0]); i = 1
    segs = []
    for _ in range(n):
        x1, y1, x2, y2 = map(float, tok[i:i + 4]); i += 4
        segs.append(Segment(Point(x1, y1), Point(x2, y2)))
    r = Rect(*map(float, tok[i:i + 4]))

    pts = [p for s in segs for p in (s.a, s.b)] + \
          [Point(r.xmin, r.ymin), Point(r.xmax, r.ymax)]
    xmin = min(p.x for p in pts); xmax = max(p.x for p in pts)
    ymin = min(p.y for p in pts); ymax = max(p.y for p in pts)
    s = min((W - 2 * PAD) / max(xmax - xmin, 1e-6),
            (H - 2 * PAD) / max(ymax - ymin, 1e-6))
    ox = PAD + (W - 2 * PAD - (xmax - xmin) * s) / 2
    oy = H - PAD - (H - 2 * PAD - (ymax - ymin) * s) / 2

    mode = 1          # 默认 Liang-Barsky（变体 2）
    drag = False
    drag_off = (0, 0)
    poly = [Point(100, 100), Point(800, 200), Point(400, 450),
            Point(700, 620), Point(200, 600)]   # 凹多边形演示 

    while True:
        for e in pygame.event.get():
            if e.type == pygame.QUIT:
                pygame.quit(); sys.exit()
            if e.type == pygame.KEYDOWN:
                if e.key == pygame.K_1: mode = 0   # SC
                if e.key == pygame.K_2: mode = 1   # LB（你变体）
                if e.key == pygame.K_3: mode = 2   # Cyrus-Beck
                if e.key == pygame.K_4: mode = 3   # Weiler-Atherton
            if e.type == pygame.MOUSEBUTTONDOWN:
                mx, my = pygame.mouse.get_pos()
                wx, wy = (mx - ox) / s, (oy - my) / s
                if r.xmin <= wx <= r.xmax and r.ymin <= wy <= r.ymax:
                    drag = True
                    drag_off = (wx - (r.xmin + r.xmax) / 2,
                                wy - (r.ymin + r.ymax) / 2)
            if e.type == pygame.MOUSEBUTTONUP:
                drag = False
            if e.type == pygame.MOUSEMOTION and drag:
                mx, my = e.mouse.pos
                wx, wy = (mx - ox) / s, (oy - my) / s
                cx, cy = wx - drag_off[0], wy - drag_off[1]
                hw = (r.xmax - r.xmin) / 2
                hh = (r.ymax - r.ymin) / 2
                r.xmin, r.xmax = cx - hw, cx + hw
                r.ymin, r.ymax = cy - hh, cy + hh

        screen.fill((15, 15, 25))
        pygame.draw.line(screen, (60, 60, 80),
                         to_screen(Point(xmin, 0), s, ox, oy),
                         to_screen(Point(xmax, 0), s, ox, oy))
        pygame.draw.line(screen, (60, 60, 80),
                         to_screen(Point(0, ymin), s, ox, oy),
                         to_screen(Point(0, ymax), s, ox, oy))

        wp = [to_screen(Point(r.xmin, r.ymin), s, ox, oy),
              to_screen(Point(r.xmax, r.ymin), s, ox, oy),
              to_screen(Point(r.xmax, r.ymax), s, ox, oy),
              to_screen(Point(r.xmin, r.ymax), s, ox, oy)]
        pygame.draw.polygon(screen, (60, 200, 255), wp, 2)

        for sg in segs:
            pygame.draw.line(screen, (90, 90, 120),
                             to_screen(sg.a, s, ox, oy),
                             to_screen(sg.b, s, ox, oy), 1)

        visible = []
        if mode == 0:
            for sg in segs:
                v = sutherland_cohen(sg, r)
                if v: visible.append(v)
        elif mode == 1:
            for sg in segs:
                v = liang_barsky(sg, r)
                if v: visible.append(v)
        elif mode == 2:
            for sg in segs:
                v = clip_segment_by_convex(sg, poly)
                if v: visible.append(v)
        else:
            for sg in segs:
                visible.extend(weiler_atherton(sg, poly))

        for sg in visible:
            pygame.draw.line(screen, (255, 80, 120),
                             to_screen(sg.a, s, ox, oy),
                             to_screen(sg.b, s, ox, oy), 3)

        if mode in (2, 3):
            pygame.draw.polygon(screen, (80, 255, 120),
                                [to_screen(p, s, ox, oy) for p in poly], 2)

        names = ["Sutherland-Cohen", "Liang-Barsky",
                 "Cyrus-Beck", "Weiler-Atherton"]
        hud = [f"mode: {names[mode]}  (1-4 切换)",
               "拖动蓝色矩形移动窗口",
               f"segments: {len(segs)}  visible: {len(visible)}"]
        for k, t in enumerate(hud):
            screen.blit(font.render(t, True, (230, 230, 230)), (10, 10 + k * 20))

        pygame.display.flip()
        clock.tick(60)


if __name__ == "__main__":
    main(sys.argv[1] if len(sys.argv) > 1 else "samples/input.txt")