from OpenGL.GL import *
from OpenGL.GLUT import *
from OpenGL.GLU import *
import math
import random

fovY = 75
GRID_LENGTH = 600

STATION_X = [-150, 0, 150]
STATION_NAMES = ["Left", "Center", "Right"]
COUNTER_TOP = 60
CUST_Y = 150
SPAWN_Y = 540
BARISTA_Y = -95
MAX_MISSED = 5

#colors
WHITE = (1, 1, 1)
CREAM = (0.96, 0.97, 0.93)
LGREEN = (0.82, 0.92, 0.52)
GREEN = (0.60, 0.80, 0.18)
DGREEN = (0.36, 0.58, 0.12)
GRAY = (0.80, 0.82, 0.78)
FLOORCOLOR = (0.86, 0.88, 0.84)
TEXTCOLOR = (0.25, 0.42, 0.05)

#menu
ITEMS = {
    1: {'name': 'Brown Sugar Boba', 'price': 150, 'col': (0.5, 0.3, 0.15)},
    2: {'name': 'Mango Tea', 'price': 120, 'col': (1.0, 0.75, 0.15)},
    3: {'name': 'Vanilla Soft Serve', 'price': 100, 'col': (1.0, 0.97, 0.8)},
    4: {'name': 'Choco Sundae', 'price': 130, 'col': (0.45, 0.25, 0.12)},
}

SHIRTS = [(0.9, 0.4, 0.4), (0.4, 0.55, 0.9), (0.95, 0.8, 0.3), (0.7, 0.5, 0.85), (0.95, 0.6, 0.75)]
SKINS = [(0.95, 0.78, 0.62), (0.78, 0.58, 0.42), (0.6, 0.42, 0.3)]
CAM_NAMES = ["Barista View", "Front View", "Overview"]

# camera variables
quad = None
cam_eye = (0, -320, 240)
cam_preset = 0
cam_orbit = 0
cam_height = 0

neon_on = True
earnings = 0
outlets = 1
served = 0
missed = 0
game_over = False
paused = False
frame = 0
bar_x = 0
bar_station = 1
bar_phase = 0
customers = []
stations = []
particles = []
spawn_timer = 60
celeb_t = 0
msg = ""
msg_t = 0

def new_station():
    return {'item': 0, 'fill': 0, 'scoops': 0, 'topping': False, 'ready': False,
            'disp': False, 'nozzle': 0, 'lever': 0, 'lever_t': 0, 'slide': None, 'cust': None}

def set_msg(text):
    global msg, msg_t
    msg = text
    msg_t = 150

#the x-coordinate of the items
def item_x(kind, i):
    if kind >= 3:
        return STATION_X[i] + 42
    return STATION_X[i]

def box(x, y, z, sx, sy, sz, color):
    glColor3f(color[0], color[1], color[2])
    glPushMatrix()
    glTranslatef(x, y, z)
    glScalef(sx, sy, sz)
    glutSolidCube(1)
    glPopMatrix()

def ball(x, y, z, r, col):
    glColor3f(col[0], col[1], col[2])
    glPushMatrix()
    glTranslatef(x, y, z)
    gluSphere(quad, r, 10, 10)
    glPopMatrix()

def cyl(x, y, z, r1, r2, h, col):
    glColor3f(col[0], col[1], col[2])
    glPushMatrix()
    glTranslatef(x, y, z)
    gluCylinder(quad,r1, r2, h,12, 1)
    glPopMatrix()

#feature 1 (Station navigation and barista body with animation) A/D to move my guy
def draw_limb(x,y,z,angle,w,l,col):
    glPushMatrix()
    glTranslatef(x,y,z)
    glRotate(angle,1,0,0)
    glTranslatef(0,0, -l/2)
    glScalef(w,w,l)
    glColor3f(col[0],col[1], col[2])
    glutSolidCube(1)
    glPopMatrix()

#used in both feature 1 and 4 (barista and customer)
def draw_person(x, y, yaw, leg, armL, armR, head_turn, shirt, pants, skin, apron):
    fx = -math.sin(math.radians(yaw))
    fy = math.cos(math.radians(yaw))
    facing_cam = (cam_eye[0] - x) * fx + (cam_eye[1] - y) * fy > 0

    glPushMatrix()
    glTranslatef(x, y, 0)
    glRotatef(yaw, 0, 0, 1)
    # legs
    draw_limb(-9, 0, 50, leg, 14, 50, pants)
    draw_limb(9, 0, 50, -leg, 14, 50, pants)

    # body
    box(0, 0, 78, 34, 18, 56, shirt)
    if apron and facing_cam:
        box(0, 10, 74, 30, 2, 40, WHITE)

    # arms
    draw_limb(-23, 0, 104, armL, 10, 46, shirt)
    draw_limb(23, 0, 104, armR, 10, 46, shirt)

    # head
    glPushMatrix()
    glTranslatef(0, 0, 122)
    glRotatef(head_turn, 0, 0, 1)
    ball(0, 0, 0, 14, skin)
    if facing_cam:
        ball(-5, 12, 2, 2, (0, 0, 0))
        ball(5, 12, 2, 2, (0, 0, 0))
    glPopMatrix()
    glPopMatrix()

def draw_barista():
    draw_person(bar_x, BARISTA_Y, 0, 0, 0,0, 0,
                DGREEN, (0.3, 0.3, 0.35), SKINS[0], True)

#sliding to chosen statiooon
def update_barista():
    global bar_x
    bar_x += (STATION_X[bar_station] - bar_x) * 0.15



#featur 2 (drink and boba dispenser stuff) 1,2 to select drink, space to dispense
def draw_drink(kind,fill,straw):
    color = ITEMS[kind]['col']
    cyl(0, 0, 0, 14, 18, 40, WHITE)
    if fill > 0.02:
        h = 34 * fill
        cyl(0, 0, 2, 12.5, 12.5 + h * 0.1, h, color)
        for k in range(int(fill * 8)):
            a = k * 0.8
            ball(6 * math.cos(a), 6 * math.sin(a), 5, 3.3, (0.1, 0.05, 0.05))
    if straw:
        glPushMatrix()
        glTranslatef(3, 0, 10)
        glRotatef(8, 0, 1, 0)
        cyl(0, 0, 0, 1.8, 1.8, 50, (1, 0.5, 0.65))
        glPopMatrix()

def draw_drink_machine(i):
    s = stations[i]
    sx = STATION_X[i]
    box(sx - 50, 10, 110, 26, 26, 100, CREAM)
    box(sx - 50, -3, 135, 20, 2, 22, GREEN)
    box(sx - 25, 10, 152, 50, 14, 14, GRAY)
    glPushMatrix()
    glTranslatef(sx, 10, 150)
    glRotatef(-75 - 105 * s['nozzle'], 0, 1, 0)
    glColor3f(0.5, 0.55, 0.5)
    gluCylinder(quad, 6, 3, 42, 10, 1)
    glPopMatrix()
    ball(sx, 10, 150, 8, GRAY)
    if s['disp'] and s['nozzle'] >= 1 and s['item'] in (1, 2):
        level = 62 + 34 * s['fill']
        if 108 - level > 1:
            cyl(sx, 10, level, 1.8, 1.8, 108 - level, ITEMS[s['item']]['col'])

def update_drink(s):
        if s['disp']:
            s['nozzle'] = min(1, s['nozzle'] + 0.07)
            if s['nozzle'] >= 1:
                s['fill'] += 0.011
                if s['fill'] >= 1:
                    s['fill'] = 1
                    s['disp'] = False
                    s['ready'] = True
        else:
            s['nozzle'] = max(0, s['nozzle'] - 0.07)

#feature 3(ice cream)

def draw_icecream(kind, scoops, topping):
    #icecream cone with scoops
    col = ITEMS[kind]['col']
    cyl(0, 0, 2, 3, 14, 30, (0.9, 0.7, 0.4))
    for i in range(scoops):
        ball(0, 0, 34 + i * 15, 13.5, col)
    if topping and scoops > 0:
        ball(0, 0, 34 + scoops * 15, 4.5, (0.9, 0.1, 0.15))



def draw_icecream_machine(i):
    # machine with a lever that pullls down
    s = stations[i]
    sx = STATION_X[i]
    box(sx + 75, 10, 120, 22, 26, 120, LGREEN)
    box(sx + 58, 10, 165, 34, 14, 12, GRAY)
    glPushMatrix()
    glTranslatef(sx + 42, 10, 159)
    glRotatef(180, 1, 0, 0)
    glColor3f(1, 1, 1)
    gluCylinder(quad, 9, 3, 14, 10, 1)
    glPopMatrix()
    glPushMatrix()
    glTranslatef(sx + 75, -6, 150)
    glRotatef(s['lever'] * 70, 1, 0, 0)
    glColor3f(0.5, 0.5, 0.5)
    gluCylinder(quad, 2.5, 2.5, 26, 8, 1)
    glTranslatef(0, 0, 26)
    glColor3f(0.9, 0.2, 0.2)
    gluSphere(quad, 5, 8, 8)
    glPopMatrix()

#feature 2 and 3 (the item standing on the counter)
def draw_station_item(i):
    s = stations[i]
    k = s['item']
    glPushMatrix()
    glTranslatef(item_x(k, i), 10, COUNTER_TOP+1)
    if k <= 2:
        draw_drink(k, s['fill'], s['ready'])
    else:
        draw_icecream(k, s['scoops'], s['topping'])
    glPopMatrix()
    if s['ready']:
        box(item_x(k, i), 10, 135, 8, 8, 8, (0.2, 0.9, 0.3))

# feature 3 (finished item slides towards the customer when u press the serve button)
def draw_slide(i):
    sl = stations[i]['slide']
    t = sl['t']
    x = sl['x0'] + (STATION_X[i] - sl['x0']) * t
    y = 10 + 55 * t
    glPushMatrix()
    glTranslatef(x, y, COUNTER_TOP + 1)
    if sl['item'] <= 2:
        draw_drink(sl['item'], 1, True)
    else:
        draw_icecream(sl['item'], sl['scoops'], sl['topping'])
    glPopMatrix()

#only the lever animation. the scoops are added when S is pressed(coded in keyboardListener)
def update_icecream(s):
    if s['lever_t'] > 0:
        s['lever_t'] -= 1
        s['lever'] = math.sin(3.14159 * (1 - s['lever_t'] / 26.0))
    else:
        s['lever'] = 0


#used when left click is pressed. just serves the prepared drink/icecream
def serve_order():
    s = stations[bar_station]
    if s['slide'] is not None:
        return
    if not s['ready']:
        set_msg("Nothing ready to serve!")
        return
    c = s['cust']
    if c is None or c['state'] != 'wait':
        set_msg("No customer waiting here")
        return
    if c['order'] != s['item']:
        set_msg("Wrong order!")
        s['item'] = 0
        s['fill'] = 0
        s['scoops'] = 0
        s['topping'] = False
        s['ready'] = False
        return
    c['state'] = 'serving'
    s['slide'] = {'item': s['item'], 'x0':item_x(s['item'], bar_station),'t': 0, 'cust': c,
                  'scoops': s['scoops'], 'topping': s['topping']}
    s['item'] = 0
    s['fill'] = 0
    s['scoops'] = 0
    s['topping'] = False
    s['ready'] = False

def update_slide(i):
    s = stations[i]
    if s['slide'] is not None:
        s['slide']['t'] += 0.04
        if s['slide']['t'] >= 1:
            finish_serve(i)

# feature 4 (customer spawn, animation) pressing N calls spawn_customer(), spawning customers without a timer.
def spawn_customer():
    free= []
    for i in range(3):
        if stations[i]['cust'] is None:
            free.append(i)
    if len(free)==0:
        return
    i = random.choice(free)
    patience = max(600, 1500-100 *(outlets-1))
    c = {'x': STATION_X[i], 'y': SPAWN_Y, 'st': i, 'order': random.randint(1, 4),
         'state': 'arrive', 'pat': patience, 'maxpat': patience, 'phase': 0, 't': 0,
         'col': random.choice(SHIRTS), 'skin': random.choice(SKINS)}
    customers.append(c)
    stations[i]['cust'] =c

def free_station(c):
    if stations[c['st']]['cust'] is c:
        stations[c['st']]['cust'] = None

def draw_customer(c):
    #walking, waving(if served) and head shaking(if not server)
    sw = math.sin(c['phase'])
    state = c['state']
    yaw = 180
    leg = 0
    aL = 0
    aR = 0
    head = 0
    if state== 'arrive':
        leg = 30 *sw
        aL = -20 *sw
        aR = 20 * sw
    elif state == 'happy':
        aR = 160
        if c['t'] > 40:
            yaw = 0
            leg = 30 *sw
    elif state == 'angry':
        if c['t']<= 30:
            head = 40*math.sin(c['t'] *0.8)
        else:
            yaw = 0
            leg = 45 * sw
            aL = -40 * sw
            aR = 40 * sw
    draw_person(c['x'], c['y'], yaw, leg, aL, aR, head, c['col'], (0.3, 0.3, 0.4), c['skin'], False)

def update_spawning():
    # spawn timer (faster with more outlets)
    global spawn_timer
    spawn_timer -= 1
    if spawn_timer <= 0:
        spawn_customer()
        spawn_timer = max(110, 380 - 45 * (outlets - 1)) + random.randint(-30, 30)

def update_customers():
    #movement of every customer
    global missed, game_over
    for c in customers[:]:
        st = c['state']
        if st == 'arrive':
            c['y'] -= 2.6
            c['phase'] += 0.3
            if c['y']<=CUST_Y:
                c['y'] = CUST_Y
                c['state'] = 'wait'
        elif st == 'wait':
            # feature 5 (patience goes down, faster with more outlets)
            c['pat'] -= 1 +0.12 * (outlets-1)
            if c['pat']<=0:
                c['pat'] = 0
                c['state'] = 'angry'
                c['t'] =0
                free_station(c)
                missed +=1
                set_msg("A customer left angry!")
                if missed >= MAX_MISSED:
                    game_over = True
        elif st == 'happy':
            c['t'] +=1
            if c['t'] >30:
                c['y'] += 5.5
                c['phase'] += 0.6
        if (st=='happy' or st== 'angry') and c['y'] > SPAWN_Y + 40:
            customers.remove(c)

#feature 5 bubble, spinning mini item, patience bar under it
def draw_bubble(c):
    x = c['x']
    y = c['y']
    z = 205
    f = c['pat'] / c['maxpat']
    box(x, y, z, 58, 4, 54, GREEN)
    box(x, y - 1, z, 52, 4, 48, WHITE)
    glPushMatrix()
    glTranslatef(x, y - 3, z - 16)
    glScalef(0.5, 0.5, 0.5)
    glRotatef(frame * 3, 0, 0, 1)
    if c['order'] <= 2:
        draw_drink(c['order'], 1, True)
    else:
        draw_icecream(c['order'], 2, c['order'] == 4)
    glPopMatrix()

    #bar: width shrinks
    box(x, y - 2, z - 34, 52, 5, 8, (0.2, 0.2, 0.2))
    w = max(1, 50 * f)
    if f > 0.5:
        col = (2 * (1 - f), 1, 0)
    else:
        col = (1, 2 * f, 0)
    box(x - (50 - w) / 2, y - 4, z - 34, w, 5, 5, col)
    ball(x, y, z - 47, 4, WHITE)
    ball(x, y, z - 56, 2.5, WHITE)

#feature 6 (customer got the order, add money, checkk for new outlet)
def finish_serve(i):
    global earnings, outlets, served, celeb_t
    s = stations[i]
    sl = s['slide']
    c = sl['cust']
    s['slide'] = None
    c['state'] = 'happy'
    c['t'] = 0
    free_station(c)
    gain = int(ITEMS[sl['item']]['price'] * (1 + 0.5 * c['pat'] / c['maxpat']))
    earnings += gain
    served += 1
    set_msg("Served!  +Tk " + str(gain))
    if 1 + earnings // 1000 > outlets:
        outlets = 1 + earnings // 1000
        celeb_t = 180
        set_msg("New outlet unlocked!")

def draw_celebration():
    #banner and star burst
    age = 180 - celeb_t
    box(0, 15, 330, 300, 6, 46, DGREEN)
    box(0, 12, 330, 288, 6, 34, WHITE)
    r = 30 + age * 1.7
    for k in range(10):
        a = 6.28 * k / 10
        if k % 2 == 0:
            glColor3f(1, 0.85, 0.1)
        else:
            glColor3f(0.4, 0.9, 0.5)
        glPushMatrix()
        glTranslatef(r * math.cos(a), 15, 270 + r * 0.55 * math.sin(a))
        glutSolidCube(12)
        glRotatef(45, 0, 1, 0)
        glutSolidCube(12)
        glPopMatrix()

#feature 7 (outlet interior and ambient particle effects)

def accent():
    #feature 7 accent light color, L switches it
    if neon_on:
        return (0.72, 1.0, 0.2)
    return (0.7, 0.75, 0.6)

FONT = {
    'C': [" ### ", "#   #", "#    ", "#    ", "#    ", "#   #", " ### "],
    'h': ["#    ", "#    ", "#### ", "#   #", "#   #", "#   #", "#   #"],
    'a': ["     ", "     ", " ### ", "    #", " ####", "#   #", " ####"],
    'S': [" ####", "#    ", "#    ", " ### ", "    #", "    #", "#### "],
    'o': ["     ", "     ", " ### ", "#   #", "#   #", "#   #", " ### "],
    'r': ["     ", "     ", "# ## ", "##  #", "#    ", "#    ", "#    "],
    'w': ["     ", "     ", "#   #", "#   #", "# # #", "## ##", "#   #"],
}


def draw_word(word, cx, y, cz, u, col, dirx):
    # uses the dictionary to build the "ChaSorrow"
    total = len(word) * 6 - 1
    for n in range(len(word)):
        pat = FONT[word[n]]
        for row in range(7):
            for c in range(5):
                if pat[row][c] == '#':
                    ux = n * 6 + c - (total - 1) / 2.0
                    box(cx + dirx * ux * u, y, cz + (3 - row) * u, u, 3, u, col)
def draw_floor():
    # white and light green tiles
    glBegin(GL_QUADS)
    for i in range(12):
        for j in range(11):
            x0 = -600 + i * 100
            y0 = -500 + j * 100
            if (i + j) % 2 == 0:
                glColor3f(1, 1, 1)
            else:
                glColor3f(FLOORCOLOR[0], FLOORCOLOR[1], FLOORCOLOR[2])
            glVertex3f(x0, y0, 0)
            glVertex3f(x0 + 100, y0, 0)
            glVertex3f(x0 + 100, y0 + 100, 0)
            glVertex3f(x0, y0 + 100, 0)
    glEnd()

def draw_back_wall():
    # wall, menu board, shelves with cups
    box(0, -505, 150, 1200, 10, 300, CREAM)
    box(0, -499, 268, 1200, 2, 64, GREEN)
    if cam_eye[1] > 15:
        draw_word("ChaSorrow", 0, -496, 268, 5, WHITE, -1)
    box(0, -495, 215, 230, 3, 80, accent())
    box(0, -493, 215, 220, 3, 70, WHITE)
    for n in range(4):
        box(-20, -491, 238 - n * 16, 150, 2, 8, ITEMS[n + 1]['col'])
    tubs = [(0.9, 0.6, 0.3), (0.5, 0.8, 0.5), (0.95, 0.6, 0.7)]
    for sx in (-380, 380):
        for zz in (130, 190):
            box(sx, -480, zz, 200, 30, 6, WHITE)
            for j in range(3):
                cyl(sx - 70 + j * 36, -480, zz + 3, 11, 11, 22, tubs[j])
            cyl(sx + 70, -480, zz + 3, 8, 10, 22, CREAM)

def draw_side_wall(x):
    box(x, 30, 150, 10, 1100, 300, CREAM)
    box(x, 30, 268, 12, 1100, 64, GREEN)

def draw_storefront():

    box(-500, 560, 130, 40, 40, 260, WHITE)
    box(500, 560, 130, 40, 40, 260, WHITE)
    box(0, 560, 290, 1040, 40, 60, GREEN)
    box(0, 538, 262, 1000, 4, 5, accent())
    if cam_eye[1] <= 15:
        draw_word("ChaSorrow", 0, 538, 290, 7, WHITE, 1)

def draw_counter():
    #counter, current barista pad is yellow
    box(0, 15, 30, 540, 110, 60, GREEN)
    box(0, 15, 61, 548, 118, 3, WHITE)
    box(0, 72, 8, 520, 2, 5, accent())
    if cam_eye[1] > 15:
        draw_word("ChaSorrow", 0, 72, 30, 5, WHITE, -1)
    for i in range(3):
        if i == bar_station:
            box(STATION_X[i], 10, 63, 74, 58, 1, (1, 0.95, 0.4))
        else:
            box(STATION_X[i], 10, 63, 74, 58, 1, CREAM)

def draw_particle(p):
   # for the ambience
    r = 2 + 4 * (1 - p['life'] / p['max'])
    if p['k'] == 'hot':
        ball(p['x'], p['y'], p['z'], r, (0.95, 0.95, 0.95))
    else:
        ball(p['x'], p['y'], p['z'], r, (0.75, 0.92, 1.0))

def update_particles():
    # feature 7 (steam goes up from drink machines, cold vapor goes down from ice cream)
    if len(particles) < 40:
        for i in range(3):
            if frame % 15 == i * 4:
                particles.append({'k': 'hot', 'x': STATION_X[i] - 50, 'y': 10, 'z': 162,
                                  'vz': 0.7, 'life': 60, 'max': 60})
            if frame % 15 == i * 4 + 2:
                particles.append({'k': 'cold', 'x': STATION_X[i] + 42, 'y': 10, 'z': 144,
                                  'vz': -0.6, 'life': 50, 'max': 50})
    for p in particles[:]:
        p['z'] += p['vz']
        p['life'] -= 1
        if p['life'] <= 0 or p['z'] < COUNTER_TOP + 2:
            particles.remove(p)

# feature 8(camera angles, manual camera) press C to change perspective, arrow keys to control camera, right click to reset
def setupCamera():
    global cam_eye
    glMatrixMode(GL_PROJECTION)
    glLoadIdentity()
    gluPerspective(fovY, 1.25, 0.1, 1500)
    glMatrixMode(GL_MODELVIEW)
    glLoadIdentity()

    if cam_preset == 0:
        ex, ey, ez = bar_x + 60, -320, 240
        tx, ty, tz = bar_x * 0.6, 60, 60
    elif cam_preset == 1:
        ex, ey, ez = 0, 420, 220
        tx, ty, tz = 0, -30, 70
    else:
        ex, ey, ez = 480, 300, 360
        tx, ty, tz = 0, 0, 60

    # orbit around the counter
    a = math.radians(cam_orbit)
    dx = ex
    dy = ey - 15
    ex = dx * math.cos(a) - dy * math.sin(a)
    ey = dx * math.sin(a) + dy * math.cos(a) + 15
    ez += cam_height

    cam_eye = (ex, ey, ez)
    gluLookAt(ex, ey, ez, tx, ty, tz, 0, 0, 1)

def specialKeyListener(key, x, y):
    global cam_orbit, cam_height
    if key == GLUT_KEY_LEFT:
        cam_orbit -= 3
    if key == GLUT_KEY_RIGHT:
        cam_orbit += 3
    if key == GLUT_KEY_UP:
        cam_height = min(400, cam_height + 10)
    if key == GLUT_KEY_DOWN:
        cam_height = max(-120, cam_height - 10)

#feature 9(HUD, fail, reset) press R to reset and P to pause
def draw_text(x, y, text, font=GLUT_BITMAP_HELVETICA_18, color=TEXTCOLOR):
    glColor3f(color[0], color[1], color[2])
    glMatrixMode(GL_PROJECTION)
    glPushMatrix()
    glLoadIdentity()
    gluOrtho2D(0, 1000, 0, 800)
    glMatrixMode(GL_MODELVIEW)
    glPushMatrix()
    glLoadIdentity()
    glRasterPos2f(x, y)
    for ch in text:
        glutBitmapCharacter(font, ord(ch))
    glPopMatrix()
    glMatrixMode(GL_PROJECTION)
    glPopMatrix()
    glMatrixMode(GL_MODELVIEW)

def draw_rect(x1, y1, x2, y2, col):
    # flat panel behind the text
    glMatrixMode(GL_PROJECTION)
    glPushMatrix()
    glLoadIdentity()
    gluOrtho2D(0, 1000, 0, 800)
    glMatrixMode(GL_MODELVIEW)
    glPushMatrix()
    glLoadIdentity()
    glColor3f(col[0], col[1], col[2])
    glBegin(GL_QUADS)
    glVertex3f(x1, y1, 0)
    glVertex3f(x2, y1, 0)
    glVertex3f(x2, y2, 0)
    glVertex3f(x1, y2, 0)
    glEnd()
    glPopMatrix()
    glMatrixMode(GL_PROJECTION)
    glPopMatrix()
    glMatrixMode(GL_MODELVIEW)

def status_text(s):
    k = s['item']
    if k == 0:
        return "None"
    if s['ready']:
        return ITEMS[k]['name'] + " (READY)"
    if k <= 2:
        return ITEMS[k]['name'] + " (" + str(int(s['fill'] * 100)) + "%)"
    return ITEMS[k]['name'] + " (" + str(s['scoops']) + " scoop(s))"

def draw_hud():
    #Feature 9 (earnings, outlets, selection, served, missed)
    draw_text(12, 770, "ChaSorrow   Outlets: " + str(outlets) + "   Earnings: Tk " + str(earnings))
    draw_text(12, 744, "Next outlet at Tk " + str(outlets * 1000), GLUT_BITMAP_HELVETICA_12)
    draw_text(12, 720, "Selected: " + status_text(stations[bar_station]) + " @ " + STATION_NAMES[bar_station],
              GLUT_BITMAP_HELVETICA_12)
    draw_text(12, 696, "Served: " + str(served) + "    Missed: " + str(missed) + "/" + str(MAX_MISSED))

    draw_text(752, 775, "MENU", GLUT_BITMAP_HELVETICA_12)
    for n in range(4):
        draw_text(752, 757 - n * 16, str(n + 1) + "  " + ITEMS[n + 1]['name'] + "  Tk" + str(ITEMS[n + 1]['price']),
                  GLUT_BITMAP_HELVETICA_12)
    draw_text(752, 695, "Cam: " + CAM_NAMES[cam_preset], GLUT_BITMAP_HELVETICA_10)


    draw_text(12, 36, "A/D move | 1-2 drinks, SPACE dispense | 3-4 ice cream, S scoop | Left Click serve",
              GLUT_BITMAP_HELVETICA_12)
    draw_text(12, 16, "C camera | Arrows orbit/height | Right Click reset cam | L light | N spawn | P pause | R restart",
              GLUT_BITMAP_HELVETICA_12)

    if msg_t > 0 and not game_over:

        draw_text(330, 128, msg)
    if celeb_t > 0:
        draw_text(300, 650, "NEW OUTLET UNLOCKED!  Outlet #" + str(outlets), GLUT_BITMAP_TIMES_ROMAN_24)
    if paused and not game_over:

        draw_text(380, 400, "PAUSED - press P", GLUT_BITMAP_TIMES_ROMAN_24)
    if game_over:
        draw_rect(250, 300, 750, 520, (0.9, 0.3, 0.3))
        draw_text(390, 470, "SHIFT FAILED", GLUT_BITMAP_TIMES_ROMAN_24, (1, 1, 1))
        draw_text(330, 420, "You missed " + str(MAX_MISSED) + " customers.", GLUT_BITMAP_HELVETICA_18, (1, 1, 1))
        draw_text(330, 390, "Final earnings: Tk " + str(earnings), GLUT_BITMAP_HELVETICA_18, (1, 1, 1))
        draw_text(330, 360, "Customers served: " + str(served), GLUT_BITMAP_HELVETICA_18, (1, 1, 1))
        draw_text(330, 320, "Press R to restart", GLUT_BITMAP_HELVETICA_18, (1, 1, 1))

def reset_game():
    # R key, resets everything
    global earnings, outlets, served, missed, game_over, paused, frame
    global bar_x, bar_station, bar_phase, customers, stations, particles
    global spawn_timer, celeb_t, msg, msg_t
    earnings = 0
    outlets = 1
    served = 0
    missed = 0
    game_over = False
    paused = False
    frame = 0
    bar_x = 0
    bar_station = 1
    bar_phase = 0
    customers = []
    stations = [new_station(), new_station(), new_station()]
    particles = []
    spawn_timer = 40
    celeb_t = 0
    msg = ""
    msg_t = 0


#input and drawing(no more feature stuff from here, just representation)
def keyboardListener(key, x, y):
    global bar_station, neon_on, cam_preset, paused
    k = key.lower()

    # Feature 9
    if k == b'r':
        reset_game()
        return
    if k == b'p':
        if not game_over:
            paused = not paused
        return
    # Feature 7
    if k == b'l':
        neon_on = not neon_on
        return
    # Feature 8
    if k == b'c':
        cam_preset = (cam_preset + 1) % 3
        return

    if game_over or paused:
        return
    s = stations[bar_station]

    # Feature 1
    if k == b'a':
        bar_station = max(0, bar_station - 1)
    elif k == b'd':
        bar_station = min(2, bar_station + 1)
    # Feature 4
    elif k == b'n':
        spawn_customer()
    # Feature 2 and 3: choose item
    elif k in (b'1', b'2', b'3', b'4'):
        s['item'] = int(k)
        s['fill'] = 0
        s['scoops'] = 0
        s['topping'] = False
        s['ready'] = False
        s['disp'] = False
        s['lever_t'] = 0
        s['lever'] = 0
        set_msg("Selected " + ITEMS[int(k)]['name'])
    # Feature 2: dispense
    elif k == b' ':
        if s['item'] in (1, 2):
            if not s['ready'] and not s['disp']:
                s['disp'] = True
        elif s['item'] in (3, 4):
            set_msg("Use S for ice cream")
        else:
            set_msg("Pick an item first (1-4)")
    # Feature 3: scoop
    elif k == b's':
        if s['item'] in (3, 4):
            if s['lever_t'] == 0 and not (s['scoops'] >= 2 and s['topping']):
                if s['scoops'] < 2:
                    s['scoops'] += 1
                    s['ready'] = True
                else:
                    s['topping'] = True
                s['lever_t'] = 26
        elif s['item'] in (1, 2):
            set_msg("Use SPACE for drinks")
        else:
            set_msg("Pick an item first (1-4)")



def mouseListener(button, state, x, y):
    if state != GLUT_DOWN:
        return
    if button == GLUT_LEFT_BUTTON:     #for feature 3(serve)
        if not paused and not game_over:
            serve_order()
    if button == GLUT_RIGHT_BUTTON:         #for feature 8(reset camera)
        global cam_preset, cam_orbit, cam_height
        cam_preset = 0
        cam_orbit = 0
        cam_height = 0


def update():
    global frame, msg_t, celeb_t
    frame += 1
    update_barista()
    update_spawning()
    update_customers()
    for i in range(3):
        update_drink(stations[i])
        update_icecream(stations[i])
        update_slide(i)
    update_particles()
    if celeb_t > 0:
        celeb_t -= 1
    if msg_t > 0:
        msg_t -= 1

def draw_scene():
    glBegin(GL_QUADS)
    glColor3f(0.95, 0.97, 0.90)
    glVertex3f(-1400, 700, 0)
    glVertex3f(1400, 700, 0)
    glVertex3f(1400, 700, 800)
    glVertex3f(-1400, 700, 800)
    glEnd()
    draw_floor()
    draw_back_wall()
    draw_side_wall(-600)
    draw_side_wall(600)
    draw_storefront()

    front = cam_eye[1] > 15

    if not front:
        for c in customers:
            draw_customer(c)
            if c['state'] == 'wait' or c['state'] == 'serving':
                draw_bubble(c)
    else:
        draw_barista()

    draw_counter()
    for i in range(3):
        draw_drink_machine(i)
        draw_icecream_machine(i)
        if stations[i]['item'] != 0:
            draw_station_item(i)
        if stations[i]['slide'] is not None:
            draw_slide(i)
    for p in particles:
        draw_particle(p)
    if celeb_t > 0:
        draw_celebration()

    if front:
        for c in customers:
            draw_customer(c)
            if c['state'] == 'wait' or c['state'] == 'serving':
                draw_bubble(c)
    else:
        draw_barista()


def idle():
    if not paused and not game_over:
        update()
    glutPostRedisplay()


def showScreen():
    glClear(GL_COLOR_BUFFER_BIT | GL_DEPTH_BUFFER_BIT)
    glLoadIdentity()
    glViewport(0, 0, 1000, 800)
    setupCamera()
    draw_scene()
    draw_hud()
    glutSwapBuffers()


def main():
    global quad
    glutInit()
    glutInitDisplayMode(GLUT_DOUBLE | GLUT_RGB | GLUT_DEPTH)
    glutInitWindowSize(1000, 800)
    glutInitWindowPosition(0, 0)
    wind = glutCreateWindow(b"ChaSorrow")
    quad = gluNewQuadric()
    reset_game()

    glutDisplayFunc(showScreen)
    glutKeyboardFunc(keyboardListener)
    glutSpecialFunc(specialKeyListener)
    glutMouseFunc(mouseListener)
    glutIdleFunc(idle)


    glutMainLoop()


if __name__ == "__main__":
    main()