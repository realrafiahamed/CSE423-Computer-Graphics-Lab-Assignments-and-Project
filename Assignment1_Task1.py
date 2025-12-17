#22241052 - Rafi Ahamed - CSE423 Section 9 Lab
#Assignment 1 Task 1 

from OpenGL.GL import *
from OpenGL.GLUT import *
from OpenGL.GLU import *
import random as rnd
import math

class Scenerio:
    def __init__(self):
        global dis_width, dis_height, rain_drops, rain_speed, rain_dx, day_mode
        dis_width, dis_height = 1920, 1080
        rain_drops = []
        rain_speed = 5
        rain_dx = 0
        day_mode = False
        self.generate_rain()
    
    def generate_rain(self):
        global dis_height, dis_width, rain_drops
        for i in range(300):
            x = rnd.randint(0, dis_width)
            y = rnd.randint(0, dis_height)
            rain_drops.append([x, y])
    
    def update_rain(self):
        global dis_height, dis_width, rain_drops, rain_speed, rain_dx
        for i in rain_drops:
            i[0] += rain_dx
            i[1] -= rain_speed
            if i[0]<0:
                i[0] += dis_width
            elif i[0]>dis_width:
                i[0] -= dis_width
            if i[1] <0:
                i[0] = rnd.randint(0, dis_width)
                i[1] = dis_height
        
    def draw_rain(self):
        global rain_drops, rain_dx
        glColor3f(0.1, 0.3, 0.9)
        length = 50
        glLineWidth(2) 
        glBegin(GL_LINES)
        
        for i in rain_drops:
            x1, y1 = i[0], i[1]
            dx = max(-25, min(rain_dx, 25))
            dy = -length
            line_length = math.sqrt(dx**2 + dy**2)
            if line_length == 0:
                line_length = 1
            fxd_length = length/line_length
            dx_fxd = dx*fxd_length
            dy_fxd = dy*fxd_length
            glVertex2f(x1, y1)
            glVertex2f(x1 + dx_fxd , y1+dy_fxd)
        glEnd()
    
    def draw_house(self):
        glColor3f(1.0, 1.0, 1.0) #wall Color
        glBegin(GL_TRIANGLES)
        glVertex2f(660, 250)
        glVertex2f(1260, 250)
        glVertex2f(1260, 500)
        glVertex2f(660, 250)
        glVertex2f(660, 500)
        glVertex2f(1260, 500)
        glEnd()

        glColor3f(0.4, 0.1, 0.8) #Roof
        glBegin(GL_TRIANGLES)
        glVertex2f(600, 500)
        glVertex2f(1300,500)
        glVertex2f(950, 650)
        glEnd()
        
        glColor3f(0.2, 0.6, 1.0) #Door
        glBegin(GL_TRIANGLES)
        glVertex2f(910, 250)
        glVertex2f(1010, 250)
        glVertex2f(1010, 420)

        glVertex2f(910, 420)
        glVertex2f(910, 250)
        glVertex2f(1010, 420)
        glEnd()

        glColor3f(0.0, 0.0, 0.0)  #Door Handel
        glPointSize(8)  
        glBegin(GL_POINTS)
        glVertex2f(1000, 350)  
        glEnd()

        for window in [800, 1070]: #window
            glColor3f(0.2, 0.6, 1.0)
            glBegin(GL_TRIANGLES)
            glVertex2f(window, 370)
            glVertex2f(window +60, 370)
            glVertex2f(window+60, 430)
            glVertex2f(window, 370)
            glVertex2f(window, 430)
            glVertex2f(window+60, 430)
            glEnd()

            glColor3f(0, 0, 0) #Window bar
            glBegin(GL_LINES)
            glVertex2f(window+30, 370)
            glVertex2f(window+30, 430)
            glVertex2f(window, 400)
            glVertex2f(window+60, 400)
            glEnd()
    
    def draw_trees(self):
        global dis_width
        x = 0
        base_y = 485
        tree_width = 90
        tree_height = 100
        while x<dis_width:
            glBegin(GL_TRIANGLES)
            glColor3f(0.0, 0.5, 0.0) #Bottom Trianle
            glVertex2f(x, base_y)
            glVertex2f(x+tree_width, base_y)
        
            glColor3f(0.0, 1.0, 0.0) #Top Trianle
            glVertex2f(x+tree_width/2, base_y + tree_height)
            glEnd()
            x += tree_width
    
    def ground(self):
        global dis_width
        glColor3f(0.6, 0.4, 0.0)
        glBegin(GL_TRIANGLES)
        glVertex2f(0, 0)
        glVertex2f(dis_width, 0)
        glVertex2f(dis_width, 620)
        glVertex2f(0, 0)
        glVertex2f(0, 620)
        glVertex2f(dis_width, 620)
        glEnd()
    
    def display(self):
        global day_mode
        glClear(GL_COLOR_BUFFER_BIT | GL_DEPTH_BUFFER_BIT)
        glLoadIdentity()
        if day_mode:
            glClearColor(1.0, 1.0, 1.0, 1.0)
        else:
            glClearColor(0.0, 0.0, 0.0, 1.0)
        self.ground()
        self.draw_trees()
        self.draw_house()
        self.draw_rain()
        glutSwapBuffers()

    def move(self):
        self.update_rain()
        glutPostRedisplay()
    
    def key_command(self, key, x, y):
        global rain_dx
        if key == GLUT_KEY_LEFT:
            rain_dx -= 1
        elif key == GLUT_KEY_RIGHT:
            rain_dx += 1
    
    def keyboard(self, key, x, y):
        global day_mode
        if key == b'd':
            day_mode = True
        elif key == b'n':
            day_mode = False
    
    def init(self): #setup open GL Coordinate
        global dis_width, dis_height
        glMatrixMode(GL_PROJECTION)
        glLoadIdentity()
        gluOrtho2D(0, dis_width, 0, dis_height)
        glMatrixMode(GL_MODELVIEW)
    
    def run(self):
        # Main function to run everything
        global dis_width, dis_height
        glutInit()
        glutInitWindowSize(dis_width, dis_height)
        glutInitWindowPosition(0, 0)
        glutInitDisplayMode(GLUT_DOUBLE | GLUT_RGB | GLUT_DEPTH)
        glutCreateWindow(b"Assignment1 Task 1")
        self.init()
        glutDisplayFunc(self.display)
        glutIdleFunc(self.move)
        glutSpecialFunc(self.key_command)
        glutKeyboardFunc(self.keyboard)
        glutMainLoop()

Scenerio().run()