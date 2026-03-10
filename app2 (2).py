from OpenGL.GL import *
from OpenGL.GLU import *
from OpenGL.GLUT import *
import sys
import math
import random
import time

# ================ GLOBAL VARIABLES ================
start_time = time.time()
evap_particles = []
trans_particles = []
rain_particles = []
birds = []

# Cloud system
cloud_scale = 0.3
cloud_darkness = 0.0
clouds_visible = True

# ================ INITIALIZATION ================
def init():
    global birds
    glClearColor(0.53, 0.81, 0.92, 1.0)
    glMatrixMode(GL_PROJECTION)
    glLoadIdentity()
    glOrtho(0, 1000, 0, 700, -1, 1)
    glMatrixMode(GL_MODELVIEW)
    glEnable(GL_BLEND)
    glBlendFunc(GL_SRC_ALPHA, GL_ONE_MINUS_SRC_ALPHA)
    glEnable(GL_POINT_SMOOTH)
    glEnable(GL_LINE_SMOOTH)
    glPointSize(3.0)
    glLineWidth(1.5)

    birds = []
    for _ in range(12):
        birds.append([
            random.uniform(-100, 1100),
            random.uniform(500, 650),
            random.uniform(-0.4, 0.4),
            0.0,
            random.uniform(0.8, 1.5)
        ])

# ================ BRESENHAM LINE ALGORITHM ================
def bresenham_line(x0, y0, x1, y1):
    dx = abs(x1 - x0)
    dy = abs(y1 - y0)
    sx = 1 if x0 < x1 else -1
    sy = 1 if y0 < y1 else -1
    err = dx - dy

    glBegin(GL_POINTS)
    while True:
        glVertex2f(x0, y0)
        if x0 == x1 and y0 == y1:
            break
        e2 = 2 * err
        if e2 > -dy:
            err -= dy
            x0 += sx
        if e2 < dx:
            err += dx
            y0 += sy
    glEnd()

# ================ MIDPOINT CIRCLE ALGORITHM ================
def midpoint_circle(xc, yc, r, color=(1.0, 0.9, 0.2), alpha=1.0):
    glColor4f(*color, alpha)
    x = 0
    y = r
    d = 1 - r

    glBegin(GL_POINTS)
    while x <= y:
        points = [
            (xc + x, yc + y), (xc + y, yc + x),
            (xc - x, yc + y), (xc - y, yc + x),
            (xc + x, yc - y), (xc + y, yc - x),
            (xc - x, yc - y), (xc - y, yc - x)
        ]
        for px, py in points:
            glVertex2f(px, py)
        if d < 0:
            d += 2 * x + 3
        else:
            d += 2 * (x - y) + 5
            y -= 1
        x += 1
    glEnd()

# ================ 3D-LIKE OCEAN WAVES ================
def draw_ocean_waves_3d():
    t = time.time()
    layers = [
        (0, 28, 80, 100, 0.95),
        (1, 22, 60, 130, 0.85),
        (2, 18, 100, 90, 0.75),
        (3, 12, 70, 150, 0.65)
    ]
    for layer, amp, freq, speed, brightness in layers:
        r = 0.0
        g = 0.3 + brightness * 0.2
        b = 0.8 + brightness * 0.2
        glColor3f(r, g, b)
        glBegin(GL_QUAD_STRIP)
        for px in range(0, 1001, 30):
            offset = t * speed + layer * 400
            py = 150 + math.sin((px + offset) / freq) * amp
            glVertex2f(px, 0)
            glVertex2f(px, py)
        glEnd()

# ================ HOUSE WITH FULLY FILLED SHAPE ================
def draw_house_bresenham(x, y, style=0):
    """Draw a completely filled house (base + roof) using Bresenham for outlines."""
    colors = [
        ((0.9, 0.5, 0.3), (0.7, 0.2, 0.1)),  # Orange-red
        ((0.3, 0.7, 0.9), (0.1, 0.4, 0.7)),  # Blue
        ((0.9, 0.9, 0.3), (0.8, 0.7, 0.1)),  # Yellow
    ]
    base_color, roof_color = colors[style % len(colors)]

    # Filled house base
    glColor3f(*base_color)
    glBegin(GL_QUADS)
    glVertex2f(x - 40, y)
    glVertex2f(x + 40, y)
    glVertex2f(x + 40, y + 60)
    glVertex2f(x - 40, y + 60)
    glEnd()

    # Filled roof
    glColor3f(*roof_color)
    if style % 2 == 0:
        # Filled triangular roof
        glBegin(GL_TRIANGLES)
        glVertex2f(x - 50, y + 60)
        glVertex2f(x, y + 100)
        glVertex2f(x + 50, y + 60)
        glEnd()
    else:
        # Filled flat roof
        glBegin(GL_QUADS)
        glVertex2f(x - 50, y + 60)
        glVertex2f(x + 50, y + 60)
        glVertex2f(x + 45, y + 80)
        glVertex2f(x - 45, y + 80)
        glEnd()

    # Black outline using Bresenham (entire house)
    glColor3f(0.0, 0.0, 0.0)
    glLineWidth(2)

    # Base outline
    bresenham_line(x - 40, y, x + 40, y)
    bresenham_line(x + 40, y, x + 40, y + 60)
    bresenham_line(x + 40, y + 60, x - 40, y + 60)
    bresenham_line(x - 40, y + 60, x - 40, y)

    # Roof outline
    if style % 2 == 0:
        bresenham_line(x - 50, y + 60, x, y + 100)
        bresenham_line(x, y + 100, x + 50, y + 60)
        bresenham_line(x - 50, y + 60, x + 50, y + 60)
    else:
        bresenham_line(x - 50, y + 60, x + 50, y + 60)
        bresenham_line(x - 50, y + 60, x - 45, y + 80)
        bresenham_line(x + 50, y + 60, x + 45, y + 80)
        bresenham_line(x - 45, y + 80, x + 45, y + 80)

    # Door (filled)
    glColor3f(0.4, 0.2, 0.0)
    glBegin(GL_QUADS)
    glVertex2f(x - 10, y)
    glVertex2f(x + 10, y)
    glVertex2f(x + 10, y + 35)
    glVertex2f(x - 10, y + 35)
    glEnd()

    # Small tree next to house
    tree_offset = 50 if style % 2 == 0 else -50
    draw_small_tree(x + tree_offset, y)

# ================ REST OF DRAWING FUNCTIONS (unchanged) ================
def draw_circle(x, y, r, color, alpha=1.0):
    glColor4f(*color, alpha)
    glBegin(GL_TRIANGLE_FAN)
    glVertex2f(x, y)
    for i in range(51):
        a = 2 * math.pi * i / 50
        glVertex2f(x + math.cos(a) * r, y + math.sin(a) * r)
    glEnd()

def draw_cloud(x, y, scale=1.0, darkness=0.0):
    c = max(0.4, 1.0 - darkness * 0.9)
    s = scale * 0.75
    draw_circle(x, y, 30 * s, (c, c, c))
    draw_circle(x - 25 * s, y + 8 * s, 26 * s, (c, c, c))
    draw_circle(x + 25 * s, y + 8 * s, 26 * s, (c, c, c))
    draw_circle(x, y + 25 * s, 32 * s, (c, c, c))

def draw_grass(x, y, sway=0):
    glColor3f(0.1, 0.8, 0.1)
    glLineWidth(2)
    glBegin(GL_LINES)
    for _ in range(5):
        angle = random.uniform(-0.3, 0.3) + sway * 0.5
        length = random.uniform(15, 25)
        glVertex2f(x, y)
        glVertex2f(x + math.sin(angle) * length, y + math.cos(angle) * length)
    glEnd()

def draw_small_tree(x, y, sway=0):
    glColor3f(0.4, 0.25, 0.05)
    glBegin(GL_QUADS)
    glVertex2f(x - 5, y)
    glVertex2f(x + 5, y)
    glVertex2f(x + 5 + sway * 3, y + 40)
    glVertex2f(x - 5 + sway * 3, y + 40)
    glEnd()
    glPushMatrix()
    glTranslatef(sway * 5, 0, 0)
    draw_circle(x, y + 55, 25, (0.1, 0.7, 0.1))
    glPopMatrix()

def draw_banana_tree(x, y, sway=0):
    glColor3f(0.35, 0.25, 0.05)
    glBegin(GL_QUADS)
    glVertex2f(x - 8, y)
    glVertex2f(x + 8, y)
    glVertex2f(x + 8 + sway * 4, y + 60)
    glVertex2f(x - 8 + sway * 4, y + 60)
    glEnd()
    glPushMatrix()
    glTranslatef(sway * 8, 0, 0)
    glColor3f(0.05, 0.6, 0.05)
    for dx, dy, rot in [(-20, 80, 0.5), (20, 80, -0.5), (0, 95, 0), (-15, 70, 0.8), (15, 70, -0.8)]:
        glPushMatrix()
        glTranslatef(x + dx, y + dy, 0)
        glRotatef(rot * 60 + sway * 20, 0, 0, 1)
        glScalef(1.5, 0.4, 1)
        draw_circle(0, 0, 40, (0.05, 0.6, 0.05))
        glPopMatrix()
    glPopMatrix()

def draw_flowing_river():
    t = time.time()
    glColor4f(0.1, 0.5, 1.0, 0.9)
    glBegin(GL_QUADS)
    glVertex2f(600, 380); glVertex2f(1000, 200)
    glVertex2f(1000, 160); glVertex2f(580, 360)
    glEnd()
    glColor4f(0.4, 0.75, 1.0, 0.5)
    glLineWidth(2)
    for i in range(8):
        offset = (t * 40 + i * 120) % 800
        glBegin(GL_LINE_STRIP)
        for step in range(20):
            prog = step / 19.0
            px = 600 + prog * 400 + offset
            py = 380 - prog * 220
            if px > 1000: break
            glVertex2f(px, py)
        glEnd()

def draw_sun_glow(x, y, intensity):
    if intensity < 0.5: return
    for i in range(6):
        alpha = intensity * (0.45 - i * 0.06)
        radius = 80 + i * 35
        glColor4f(1.0, 0.9, 0.3, alpha)
        draw_circle(x, y, radius, (1.0, 0.9, 0.3), alpha)

def draw_mountain(x1, y1, x2, y2, x3, y3, snow=False):
    glColor3f(0.45, 0.35, 0.25)
    glBegin(GL_TRIANGLES)
    glVertex2f(x1, y1); glVertex2f(x2, y2); glVertex2f(x3, y3)
    glEnd()
    if snow:
        glColor3f(0.95, 0.95, 1.0)
        glBegin(GL_TRIANGLES)
        glVertex2f(x2 - 40, y2 - 20)
        glVertex2f(x2, y2 + 20)
        glVertex2f(x2 + 40, y2 - 20)
        glEnd()

def draw_bird(x, y, angle, flap_timer):
    glPushMatrix()
    glTranslatef(x, y, 0)
    glRotatef(math.degrees(angle), 0, 0, 1)
    glScalef(0.55, 0.55, 1)
    glColor3f(0.1, 0.1, 0.1)
    glBegin(GL_TRIANGLE_FAN)
    for i in range(20):
        a = math.pi * i / 10
        glVertex2f(math.cos(a) * 16, math.sin(a) * 8)
    glEnd()
    flap = math.sin(flap_timer) * 30
    glColor3f(0.15, 0.15, 0.15)
    glBegin(GL_TRIANGLES)
    glVertex2f(-10, 0); glVertex2f(-32, flap); glVertex2f(-22, 6)
    glVertex2f(10, 0); glVertex2f(32, flap); glVertex2f(22, 6)
    glEnd()
    glColor3f(1.0, 0.8, 0.2)
    glBegin(GL_TRIANGLES)
    glVertex2f(16, 0); glVertex2f(26, 4); glVertex2f(26, -4)
    glEnd()
    glPopMatrix()

def draw_lightning(x, y, intensity):
    if intensity < 0.1: return
    glColor4f(1.0, 1.0, 1.0, intensity * 1.5)
    glLineWidth(3)
    glBegin(GL_LINE_STRIP)
    px, py = x, y
    for _ in range(8):
        px += random.uniform(-30, 30)
        py -= random.uniform(30, 60)
        glVertex2f(px, py)
    glEnd()

def draw_fog():
    glColor4f(0.7, 0.8, 0.9, 0.3)
    glBegin(GL_QUADS)
    glVertex2f(0, 180); glVertex2f(1000, 180)
    glVertex2f(1000, 700); glVertex2f(0, 700)
    glEnd()

def draw_text(x, y, text, color=(0, 0, 0)):
    glColor3f(*color)
    glRasterPos2f(x, y)
    for ch in text:
        glutBitmapCharacter(GLUT_BITMAP_HELVETICA_18, ord(ch))

def draw_curved_arrow(sx, sy, ex, ey, label, curve=0.3):
    glColor3f(0.2, 0.2, 0.8)
    glLineWidth(3)
    ctrl_x = (sx + ex) / 2 + curve * (ey - sy)
    ctrl_y = (sy + ey) / 2 + curve * (sx - ex)
    glBegin(GL_LINE_STRIP)
    for i in range(21):
        t = i / 20.0
        bx = (1 - t) * (1 - t) * sx + 2 * (1 - t) * t * ctrl_x + t * t * ex
        by = (1 - t) * (1 - t) * sy + 2 * (1 - t) * t * ctrl_y + t * t * ey
        glVertex2f(bx, by)
    glEnd()
    angle = math.atan2(ey - ctrl_y, ex - ctrl_x)
    sz = 18
    glBegin(GL_TRIANGLES)
    glVertex2f(ex, ey)
    glVertex2f(ex - sz * math.cos(angle - 0.4), ey - sz * math.sin(angle - 0.4))
    glVertex2f(ex - sz * math.cos(angle + 0.4), ey - sz * math.sin(angle + 0.4))
    glEnd()
    draw_text((sx + ex) / 2 + 40, (sy + ey) / 2 + 40, label, (0.1, 0.1, 0.6))

# ================ PARTICLE SYSTEM ================
def spawn_evaporation():
    if random.random() < 0.35:
        evap_particles.append([random.uniform(100, 900), 180, random.uniform(-0.3, 0.3), random.uniform(1.0, 2.5), 4.0])

def spawn_transpiration():
    tree_positions = [120, 280, 480, 520, 780, 850, 920]
    if random.random() < 0.25:
        tx = random.choice(tree_positions)
        trans_particles.append([tx + random.uniform(-20, 20), 450, random.uniform(-0.3, 0.3), random.uniform(1.2, 2.8), 4.5])

def update_and_draw_particles():
    global evap_particles, trans_particles, rain_particles

    # Evaporation
    new_evap = []
    for p in evap_particles:
        p[0] += p[2]
        p[1] += p[3]
        p[4] -= 0.02
        if p[4] > 0 and p[1] < 600:
            new_evap.append(p)
            glColor4f(0.8, 0.9, 1.0, p[4] * 0.5)
            glBegin(GL_POINTS)
            glVertex2f(p[0], p[1])
            glEnd()
    evap_particles = new_evap

    # Transpiration
    new_trans = []
    for p in trans_particles:
        p[0] += p[2]
        p[1] += p[3]
        p[4] -= 0.02
        if p[4] > 0 and p[1] < 600:
            new_trans.append(p)
            glColor4f(0.7, 0.95, 0.7, p[4] * 0.5)
            glBegin(GL_POINTS)
            glVertex2f(p[0], p[1])
            glEnd()
    trans_particles = new_trans

    # Rain
    if cloud_darkness > 0.6:
        for _ in range(int((cloud_darkness - 0.6) * 80)):
            x = random.uniform(50, 950)
            y = random.uniform(500, 680)
            rain_particles.append([x, y, random.uniform(-0.4, 0.4), random.uniform(-7, -4), 1.8])

    new_rain = []
    for p in rain_particles:
        p[0] += p[2]
        p[1] += p[3]
        p[4] -= 0.03
        if p[4] > 0 and p[1] > 50:
            new_rain.append(p)
            glColor4f(0.7, 0.85, 1.0, p[4] * 0.8)
            glBegin(GL_LINES)
            glVertex2f(p[0], p[1])
            glVertex2f(p[0] + p[2] * 10, p[1] + p[3] * 10)
            glEnd()
    rain_particles = new_rain[:1000]

# ================ MAIN DISPLAY ================
def display():
    global birds, cloud_scale, cloud_darkness, clouds_visible

    glClear(GL_COLOR_BUFFER_BIT)
    elapsed = (time.time() - start_time) % 40

    # Cloud lifecycle
    if elapsed < 15:
        cloud_scale = 0.3 + (elapsed / 15) * 1.2
        cloud_darkness = 0.0
        clouds_visible = True
    elif elapsed < 25:
        cloud_scale = 1.5
        cloud_darkness = (elapsed - 15) / 10
        clouds_visible = True
    elif elapsed < 35:
        cloud_scale = 1.5 - (elapsed - 25) / 10 * 1.2
        cloud_darkness = max(0, 1 - (elapsed - 25) / 10)
        clouds_visible = True
    else:
        cloud_scale = 0.3
        cloud_darkness = 0.0
        clouds_visible = False

    sky_dark = min(cloud_darkness * 0.6, 0.5)
    glClearColor(0.53 - sky_dark, 0.81 - sky_dark * 1.2, 0.92 - sky_dark, 1.0)
    glClear(GL_COLOR_BUFFER_BIT)

    if cloud_darkness > 0.8 and random.random() < 0.3:
        glColor4f(1, 1, 1, 0.7)
        glBegin(GL_QUADS)
        glVertex2f(0, 0); glVertex2f(1000, 0); glVertex2f(1000, 700); glVertex2f(0, 700)
        glEnd()

    draw_ocean_waves_3d()

    glColor3f(0.35, 0.7, 0.2)
    glBegin(GL_QUADS)
    glVertex2f(0, 180); glVertex2f(1000, 180); glVertex2f(1000, 380); glVertex2f(0, 380)
    glEnd()

    wind_sway = math.sin(elapsed * 3) * cloud_darkness * 0.8
    for gx in range(50, 900, 70):
        for _ in range(6):
            offset_x = random.uniform(-35, 35)
            gx_pos = gx + offset_x
            if gx_pos < 550 or gx_pos > 850:
                draw_grass(gx_pos, 380, wind_sway)

    # Houses with fully filled shapes
    draw_house_bresenham(200, 200, style=0)
    draw_house_bresenham(400, 210, style=1)
    draw_house_bresenham(650, 195, style=2)

    draw_banana_tree(120, 380, wind_sway)
    draw_banana_tree(520, 380, wind_sway)
    draw_banana_tree(850, 380, wind_sway)
    for tx in [280, 480, 780, 920]:
        draw_small_tree(tx, 380, wind_sway)

    draw_mountain(100, 380, 350, 620, 600, 380, snow=True)
    draw_mountain(500, 380, 750, 580, 950, 380, snow=True)

    sun_alpha = max(0.3, 1 - cloud_darkness)
    midpoint_circle(820, 620, 65, (1.0, 0.9, 0.2), sun_alpha * 0.7)
    midpoint_circle(820, 620, 50, (1.0, 0.85, 0.1), sun_alpha)
    if cloud_darkness < 0.3:
        draw_sun_glow(820, 620, 1.0)

    if clouds_visible:
        t = time.time()
        cx = 500 + math.sin(t * 0.3) * 120
        draw_cloud(cx - 300, 620, cloud_scale * 0.9, cloud_darkness)
        draw_cloud(cx - 150, 590, cloud_scale, cloud_darkness)
        draw_cloud(cx, 610, cloud_scale, cloud_darkness)
        draw_cloud(cx + 150, 585, cloud_scale, cloud_darkness)
        draw_cloud(cx + 300, 600, cloud_scale * 0.9, cloud_darkness)
        if cloud_darkness > 0.8:
            draw_lightning(cx, 580, cloud_darkness)

    if cloud_darkness > 0.7:
        draw_fog()

    for b in birds:
        b[0] += b[4] * math.cos(b[2])
        b[1] += b[4] * math.sin(b[2]) * 0.2
        b[3] += 0.35
        if b[0] > 1100: b[0] = -100
        if b[0] < -100: b[0] = 1100
        draw_bird(b[0], b[1], b[2], b[3])

    draw_flowing_river()

    draw_curved_arrow(500, 180, 500, 500, "Evaporation", 0.4)
    draw_curved_arrow(220, 300, 320, 580, "Transpiration", 0.35)
    draw_curved_arrow(320, 580, 600, 610, "Condensation", -0.2)
    draw_curved_arrow(600, 610, 750, 380, "Precipitation", -0.4)
    draw_curved_arrow(750, 380, 850, 180, "Runoff", 0.2)
    draw_curved_arrow(400, 380, 400, 220, "Infiltration", 0.0)

    spawn_evaporation()
    spawn_transpiration()
    update_and_draw_particles()

    draw_text(20, 650, "Water Cycle - Final with Filled Houses", (0.1, 0.1, 0.3))
    draw_text(420, 80, "Ocean", (1, 1, 1))
    draw_text(50, 280, "Land", (0, 0, 0))

    glutSwapBuffers()

# ================ TIMER & MAIN ================
def timer(v):
    glutPostRedisplay()
    glutTimerFunc(16, timer, 0)

def main():
    glutInit(sys.argv)
    glutInitDisplayMode(GLUT_DOUBLE | GLUT_RGB | GLUT_ALPHA)
    glutInitWindowSize(1000, 700)
    glutCreateWindow(b"Water Cycle - Final Project")
    init()
    glutDisplayFunc(display)
    glutTimerFunc(16, timer, 0)
    glutMainLoop()

if __name__ == "__main__":
    main()