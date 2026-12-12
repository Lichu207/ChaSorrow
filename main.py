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








def main():
    global quad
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
    glutMainLoop()


if __name__ == "__main__":
    main()