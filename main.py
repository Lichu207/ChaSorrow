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
    s['slide'] = {'item': s['item'], 'x0': item_x(s['item'], bar_station), 't': 0, 'cust': c,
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
            pass
            #finish_serve(i)                REMOVE COMMENT AFTER FEATURE 6



#for testing-----------------------
def draw_test_counter():
    box(0, 15, 30, 540, 110, 60, GREEN)
    box(0, 15, 61, 548, 118, 3, WHITE)


def draw_test_floor():
    glBegin(GL_QUADS)
    for i in range(-5, 6):
        for j in range(-4, 5):
            glColor3f(1, 1, 1) if (i + j) % 2 == 0 else glColor3f(*FLOORCOLOR)
            x0, y0 = i * 100, j * 100
            glVertex3f(x0, y0, 0)
            glVertex3f(x0 + 100, y0, 0)
            glVertex3f(x0 + 100, y0 + 100, 0)
            glVertex3f(x0, y0 + 100, 0)
    glEnd()


def setupCamera():
    glMatrixMode(GL_PROJECTION)
    glLoadIdentity()
    gluPerspective(fovY, 1.25, 0.1, 1500)
    glMatrixMode(GL_MODELVIEW)
    glLoadIdentity()
    gluLookAt(cam_eye[0], cam_eye[1], cam_eye[2], 0, 60, 60, 0, 0, 1)


def showScreen():
    glClear(GL_COLOR_BUFFER_BIT | GL_DEPTH_BUFFER_BIT)
    glLoadIdentity()
    glViewport(0, 0, 1000, 800)
    setupCamera()

    draw_test_floor()
    draw_test_counter()
    draw_barista()
    for i in range(3):
        draw_drink_machine(i)
        draw_icecream_machine(i)
        if stations[i]['item'] != 0:
            draw_station_item(i)
        if stations[i]['slide'] is not None:
            draw_slide(i)

    glutSwapBuffers()


def update():
    update_barista()
    for i in range(3):
        update_drink(stations[i])
        update_icecream(stations[i])
        update_slide(i)


def idle():
    update()
    glutPostRedisplay()


def keyboardListener(key, x, y):
    global bar_station
    k = key.lower()
    s = stations[bar_station]

    #feature 1
    if k == b'a':
        bar_station = max(0, bar_station - 1)
    elif k == b'd':
        bar_station = min(2, bar_station + 1)

    #feature 2 and 3: choose item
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

    #feature 2: dispense
    elif k == b' ':
        if s['item'] in (1, 2):
            if not s['ready'] and not s['disp']:
                s['disp'] = True
        elif s['item'] in (3, 4):
            set_msg("Use S for ice cream")
        else:
            set_msg("Pick an item first (1-4)")

    #feature 3: scoop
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
    if state == GLUT_DOWN and button == GLUT_LEFT_BUTTON:
        serve_order()
#--------------------------------------------------------


def main():
    global quad,stations #remove stations
    glutInit()
    glutInitDisplayMode(GLUT_DOUBLE | GLUT_RGB | GLUT_DEPTH)
    glutInitWindowSize(1000, 800)
    glutInitWindowPosition(0, 0)
    wind = glutCreateWindow(b"ChaSorrow")
    quad = gluNewQuadric()
    #reset_game()

    #glutDisplayFunc(showScreen)
    #glutKeyboardFunc(keyboardListener)
    #glutSpecialFunc(specialKeyListener)
    #glutMouseFunc(mouseListener)
    #glutIdleFunc(idle)
#-------------------------------------------------------------
    stations = [new_station(), new_station(), new_station()]

    glutDisplayFunc(showScreen)
    glutKeyboardFunc(keyboardListener)
    glutMouseFunc(mouseListener)
    glutIdleFunc(idle)
#----------------------------------------------

    glutMainLoop()


if __name__ == "__main__":
    main()