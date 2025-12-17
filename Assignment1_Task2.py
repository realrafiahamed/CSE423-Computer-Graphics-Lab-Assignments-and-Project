from OpenGL.GL import *
from OpenGL.GLUT import *
from OpenGL.GLU import *
import random as rnd
dis_width, dis_height = 1920, 1080
frame_count = 0
blink = True
click = 0

points = []
blink_mode = False
speed = 0.3
frozen = False
direction = [(-1, -1), (-1, 1), (1, -1), (1, 1)]

class point():
    def __init__(self, x, y, i):
        self.x = x
        self.y = y
        self.dx, self.dy = direction[i%4]
        self.r = rnd.uniform(0, 1)
        self.g = rnd.uniform(0, 1)
        self.b = rnd.uniform(0, 1)
        self.visible = True 

    def update_pos(self):
        global frozen, speed
        if not frozen:
            self.x += self.dx*speed
            self.y += self.dy*speed
        if not 0 <= self.x <= dis_width:
            self.dx *= -1
        if not 0 <= self.y <= dis_height:
            self.dy*= -1
    
    def draw(self):
        if blink_mode:
            if self.visible and blink:
                glColor3f(self.r, self.g, self.b)
            else:
                glColor3f(0, 0, 0)
        else:
            glColor3f(self.r, self.g, self.b)
        glPointSize(10)
        glBegin(GL_POINTS)
        glVertex2f(self.x, self.y)
        glEnd()
    
def display(): 
    glClear(GL_COLOR_BUFFER_BIT)
    glLoadIdentity()
    for p in points:
        p.draw()
    glutSwapBuffers()

def animate(): 
    global blink, frame_count
    if not frozen:
        for i in points:
            i.update_pos()
        if blink_mode:
            frame_count += 1
            if frame_count>= 30:
                blink = not blink
                for p in points:
                    p.visible = blink
                frame_count = 0
        else:
            for i in points:
                i.visible = True
    glutPostRedisplay()

def mouse_button(button, state, x, y):
    global blink_mode, click, frame_count, blink
    if frozen:
        return
    if state != GLUT_DOWN:
        return
    y = dis_height-y
    if button == GLUT_RIGHT_BUTTON:
        points.append(point(x, y, click))
        click += 1

    elif button == GLUT_LEFT_BUTTON:
        if blink_mode:
            blink_mode = False
        else:
            blink_mode = True
        blink = True
        frame_count = 0
        for p in points:
            p.visible = True

def keyboard_cmnd(key, x, y):
    global frozen
    if key == b' ':
        frozen = not frozen

def speed_ctrl(key, x, y):
    global speed
    if frozen:
        return
    if key == GLUT_KEY_UP:
        speed += 0.1
    elif key == GLUT_KEY_DOWN:
        speed = max(0.1, speed - 0.1)

def init():
    glMatrixMode(GL_PROJECTION)
    glLoadIdentity()
    gluOrtho2D(0, dis_width, 0, dis_height)
    glMatrixMode(GL_MODELVIEW)
    glClearColor(0.0, 0.0, 0.0, 1.0)

glutInit()
glutInitWindowSize(dis_width, dis_height)
glutInitWindowPosition(0, 0)
glutInitDisplayMode(GLUT_DOUBLE | GLUT_RGB)
glutCreateWindow(b"Assignment 1 Task 2")

init()
glutDisplayFunc(display)
glutIdleFunc(animate)
glutMouseFunc(mouse_button)
glutKeyboardFunc(keyboard_cmnd)
glutSpecialFunc(speed_ctrl)
glutMainLoop()