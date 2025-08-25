import math
import random
import pygame

pygame.init()

# ---------------- Config ----------------
WIDTH, HEIGHT = 800, 600
RADIUS = 1
N_BALLS = 1000
BORDER_PAD = 1                # extra pixels beyond radius
MAX_SPAWN_TRIES = 6000
MOBILE = True
BACKGROUND = (12, 12, 12)
BALL_COLOR = (235, 235, 235)
VEC_COLOR = (140, 180, 255)

# Physics tuning
REST_COEFF = 1.0              # 1.0 = perfectly elastic
TANGENT_DAMPING = 0.98        # slight tangential damping on wall hits
GLOBAL_DRAG = 0.999           # air resistance per frame (applied with dt)
MAX_SPEED = 1000.0            # clamp to avoid numerical spikes
GRAVITY_ACC = pygame.math.Vector2(0, 900.0)  # px/s^2 (toggleable)

# Spatial hash
CELL_SIZE = 2 * RADIUS + 2    # grid cell; ~collision horizon
# ----------------------------------------

WIN = pygame.display.set_mode((WIDTH, HEIGHT))
pygame.display.set_caption("Non-overlapping Balls — Fast & Stable")

Font = pygame.font.SysFont(None, 18)

def rand_pos():
    x = random.uniform(RADIUS + BORDER_PAD, WIDTH  - RADIUS - BORDER_PAD)
    y = random.uniform(RADIUS + BORDER_PAD, HEIGHT - RADIUS - BORDER_PAD)
    return pygame.math.Vector2(x, y)

def too_close(a, b, min_dist):
    return a.distance_squared_to(b) < (min_dist * min_dist)

def spawn_non_overlapping(n, radius):
    balls = []
    tries = 0
    min_dist = 2 * radius + 0.0001
    while len(balls) < n and tries < MAX_SPAWN_TRIES:
        tries += 1
        p = rand_pos()
        if all(not too_close(p, b["p"], min_dist) for b in balls):
            if MOBILE:
                v = pygame.math.Vector2(random.uniform(-200, 200), random.uniform(-200, 200))
                # avoid dead-still starts
                if abs(v.x) < 30 and abs(v.y) < 30:
                    v = pygame.math.Vector2(150 if random.random() < 0.5 else -150,
                                            150 if random.random() < 0.5 else -150)
            else:
                v = pygame.math.Vector2()
            balls.append({"p": p, "v": v})
    if len(balls) < n:
        raise RuntimeError(
            "Could not place all balls without overlap. Try fewer balls or smaller radius."
        )
    return balls

def clamp_vec(v, max_len):
    l2 = v.length_squared()
    if l2 > max_len * max_len:
        v.scale_to_length(max_len)
    return v

def wall_resolve(b):
    """Keep inside bounds and bounce with restitution & tangent damping."""
    p, v = b["p"], b["v"]
    left   = RADIUS + BORDER_PAD
    right  = WIDTH - RADIUS - BORDER_PAD
    top    = RADIUS + BORDER_PAD
    bottom = HEIGHT - RADIUS - BORDER_PAD

    if p.x <= left:
        p.x = left
        v.x = -v.x * REST_COEFF
        v.y *= TANGENT_DAMPING
    elif p.x >= right:
        p.x = right
        v.x = -v.x * REST_COEFF
        v.y *= TANGENT_DAMPING

    if p.y <= top:
        p.y = top
        v.y = -v.y * REST_COEFF
        v.x *= TANGENT_DAMPING
    elif p.y >= bottom:
        p.y = bottom
        v.y = -v.y * REST_COEFF
        v.x *= TANGENT_DAMPING

def collide_pair(a, b):
    """Equal-mass elastic collision with positional correction."""
    pa, pb = a["p"], b["p"]
    delta = pb - pa
    dist2 = delta.length_squared()
    min_dist = 2 * RADIUS
    if dist2 == 0:
        # rare exact overlap; random nudge
        delta = pygame.math.Vector2(random.uniform(-1, 1), random.uniform(-1, 1))
        dist2 = delta.length_squared()
    dist = math.sqrt(dist2)

    if dist < min_dist:
        # separate them evenly to resolve overlap
        n = delta / dist
        overlap = (min_dist - dist) + 1e-6
        pa -= n * (overlap * 0.5)
        pb += n * (overlap * 0.5)

        va, vb = a["v"], b["v"]
        # relative velocity along normal
        rel = va - vb
        rel_norm = rel.dot(n)

        if rel_norm > 0:
            # already separating; nothing to do
            return

        # impulse for equal mass, with restitution
        j = -(1 + REST_COEFF) * rel_norm / 2.0
        impulse = n * j
        a["v"] = va + impulse
        b["v"] = vb - impulse

def to_cell(p):
    return int(p.x // CELL_SIZE), int(p.y // CELL_SIZE)

def build_grid(balls):
    grid = {}
    for idx, b in enumerate(balls):
        cell = to_cell(b["p"])
        grid.setdefault(cell, []).append(idx)
    return grid

def nearby_indices(grid, cell):
    # Iterate this cell and the 8 neighbors
    cx, cy = cell
    for dy in (-1, 0, 1):
        for dx in (-1, 0, 1):
            c = (cx + dx, cy + dy)
            if c in grid:
                for idx in grid[c]:
                    yield idx

def draw_scene(win, balls, show_vec, fps, paused, gravity_on):
    win.fill(BACKGROUND)
    for b in balls:
        pygame.draw.circle(win, BALL_COLOR, b["p"], RADIUS)
        if show_vec:
            end = b["p"] + b["v"] * 0.02  # scaled arrow
            pygame.draw.line(win, VEC_COLOR, b["p"], end, 2)

    # HUD
    text = f"{len(balls)} balls | {fps:4.0f} FPS | {'PAUSED' if paused else 'RUN'} | Gravity: {'ON' if gravity_on else 'OFF'}"
    surf = Font.render(text, True, (180, 180, 180))
    win.blit(surf, (10, 8))
    pygame.display.flip()

def main():
    random.seed()
    clock = pygame.time.Clock()
    balls = spawn_non_overlapping(N_BALLS, RADIUS)

    paused = False
    gravity_on = False
    show_vectors = False
    running = True

    while running:
        dt_ms = clock.tick(120)  # cap to 120 Hz
        dt = dt_ms / 1000.0
        for e in pygame.event.get():
            if e.type == pygame.QUIT:
                running = False
            elif e.type == pygame.KEYDOWN:
                if e.key == pygame.K_ESCAPE:
                    running = False
                elif e.key == pygame.K_SPACE:
                    paused = not paused
                elif e.key == pygame.K_g:
                    gravity_on = not gravity_on
                elif e.key == pygame.K_v:
                    show_vectors = not show_vectors
                elif e.key == pygame.K_r:
                    # randomize velocities
                    for b in balls:
                        b["v"] = pygame.math.Vector2(random.uniform(-280, 280), random.uniform(-280, 280))

        if not paused and MOBILE:
            # Integrate with gravity & drag
            for b in balls:
                if gravity_on:
                    b["v"] += GRAVITY_ACC * dt
                # global drag (frame-rate aware)
                b["v"] *= GLOBAL_DRAG ** (dt * 60.0)
                clamp_vec(b["v"], MAX_SPEED)
                b["p"] += b["v"] * dt

            # Walls
            for b in balls:
                wall_resolve(b)

            # Collisions via spatial hash
            grid = build_grid(balls)
            visited = set()
            for cell, indices in grid.items():
                # for each index in this cell, compare with neighbors once
                for i in indices:
                    for j in nearby_indices(grid, cell):
                        if i >= j:  # avoid double check & self
                            continue
                        key = (i, j)
                        if key in visited:
                            continue
                        visited.add(key)
                        collide_pair(balls[i], balls[j])

        draw_scene(WIN, balls, show_vectors, clock.get_fps(), paused, gravity_on)

    pygame.quit()

if __name__ == "__main__":
    main()
