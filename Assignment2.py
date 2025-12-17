from OpenGL.GL import *
from OpenGL.GLUT import *
from OpenGL.GLU import *
import random
import time

class Diamond_Catcher_Game:
    def __init__(self):
        self.WIN_WIDTH = 750
        self. WIN_HEIGHT = 550
        self.catcher_width = 140
        self.catcher_height = 20
        self.catcher_x = self.WIN_WIDTH // 2
        self.catcher_y = 20
        self.diamond_size = 20
        self.diamond_x = 0
        self.diamond_y = self.WIN_HEIGHT - self.diamond_size
        self.diamond_speed = 160.0
        self.score = 0
        self.game_over = False
        self.paused = False
        self.last_update = 0.0
        self.catcher_color = (1.0, 1.0, 1.0)
        self.diamond_color = (1.0, 1.0, 1.0)
        self.button_size = 40
        self.button_y = self.WIN_HEIGHT - 50
        self.button_left_x = 50
        self.button_pause_x = self.WIN_WIDTH // 2
        self.button_exit_x = self.WIN_WIDTH - 50
        self.play_state = True

    def find_zone(self, x1, y1, x2, y2):
        dx = x2 - x1
        dy = y2 - y1
        abs_dx = abs(dx)
        abs_dy = abs(dy)
        if abs_dx >= abs_dy:
            if dx >= 0 and dy >= 0:
                return 0
            elif dx >= 0 and dy < 0:
                return 7
            elif dx < 0 and dy >= 0:
                return 3
            else:
                return 4
        else:
            if dx >= 0 and dy >= 0:
                return 1
            elif dx >= 0 and dy < 0:
                return 6
            elif dx < 0 and dy >= 0:
                return 2
            else:
                return 5

    def to_zone0(self, x, y, zone):
        if zone == 0:
           return x, y
        elif zone == 1:
            return y, x
        elif zone == 2:
            return y, -x
        elif zone == 3:
            return -x, y
        elif zone == 4:
            return -x, -y
        elif zone == 5:
            return -y, -x
        elif zone == 6:
            return -y, x
        elif zone == 7:
            return x, -y

    def from_zone0(self, x, y, zone):
        if zone == 0:
            return x, y
        elif zone == 1:
            return y, x
        elif zone == 2:
            return -y, x
        elif zone == 3:
            return -x, y
        elif zone == 4:
            return -x, -y
        elif zone == 5:
            return -y, -x
        elif zone == 6:
            return y, -x
        elif zone == 7:
            return x, -y

    def midpoint_line_draw(self, x1, y1, x2, y2):
        zone = self.find_zone(x1, y1, x2, y2)
        x1_z0, y1_z0 = self.to_zone0(x1, y1, zone)
        x2_z0, y2_z0 = self.to_zone0(x2, y2, zone)
        dx = x2_z0 - x1_z0
        dy = y2_z0 - y1_z0
        d = 2 * dy - dx
        inc_E = 2 * dy
        inc_NE = 2 * (dy - dx)
        x = x1_z0
        y = y1_z0
        points = []
        while x <= x2_z0:
            px, py = self.from_zone0(x, y, zone)
            points.append((px, py))
            if d > 0:
                y += 1
                d += inc_NE
            else:
                d += inc_E
            x += 1
        return points

    def draw_line(self, x1, y1, x2, y2):
        pts = self.midpoint_line_draw(x1, y1, x2, y2)
        glBegin(GL_POINTS)
        for (x, y) in pts:
            glVertex2i(int(x), int(y))
        glEnd()

    def draw_diamond(self, c_x, c_y, size):
        half = size // 2
        self.draw_line(c_x, c_y + half, c_x + half, c_y)
        self.draw_line(c_x + half, c_y, c_x, c_y - half)
        self.draw_line(c_x, c_y - half, c_x - half, c_y)
        self.draw_line(c_x - half, c_y, c_x, c_y + half)

    def draw_catcher(self):
        top = self.catcher_y + self.catcher_height // 2
        btm = self.catcher_y - self.catcher_height // 2
        left = self.catcher_x - self.catcher_width // 2
        right = self.catcher_x + self.catcher_width // 2
        slope_length = 20
        top_left_x = left + slope_length #shifted right
        top_right_x = right - slope_length
        self.draw_line(top_left_x, btm, top_right_x, btm) #Top Line
        self.draw_line(top_left_x, btm, left, top)
        self.draw_line(top_right_x, btm, right, top)
        self.draw_line(left, top, right, top) #Bottom Line
    
    def draw_ui_icons(self): #Helper Func
        self.draw_left_arrow(self.button_left_x, self.button_y, self.button_size)
        if self.play_state:
            self.draw_pause_icon(self.button_pause_x, self.button_y, self.button_size)
        else:
            self.draw_play_icon(self.button_pause_x, self.button_y, self.button_size)
        glColor3f(1.0, 0.0, 0.0) 
        self.draw_close_icon(self.button_exit_x, self.button_y, self.button_size)

    def draw_left_arrow(self, x, y, size):
        half = size // 2
        self.draw_line(x + half, y, x - half, y) #Base Line
        self.draw_line(x - half, y, x - half + size // 3, y + size // 3) #Upper Diagonal
        self.draw_line(x - half, y, x - half + size // 3, y - size // 3) #Bottom

    def draw_play_icon(self, x, y, size):
        half = size // 2
        self.draw_line(x - half, y + half, x + half, y) #topleft to middle right
        self.draw_line(x + half, y, x - half, y - half) #middle right to bottom
        self.draw_line(x - half, y - half, x - half, y + half) #bottomto top left

    def draw_pause_icon(self, x, y, size):
        quarter = size // 4
        half = size // 2
        self.draw_line(x - quarter, y + half, x - quarter, y - half)
        self.draw_line(x + quarter, y + half, x + quarter, y - half)

    def draw_close_icon(self, x, y, size):
        half = size // 2
        self.draw_line(x - half, y - half, x + half, y + half) #bottom l to top r
        self.draw_line(x - half, y + half, x + half, y - half) # top l to bottom r

    def has_collided(self, box1, box2):
        return (box1['x'] < box2['x'] + box2['width'] and box1['x'] + box1['width'] > box2['x'] and box1['y'] < box2['y'] + box2['height'] and box1['y'] + box1['height'] > box2['y'])

    def random_diamond_color(self):
        self.diamond_color = (random.uniform(0.5, 1.0), random.uniform(0.5, 1.0), random.uniform(0.5, 1.0))
    
    def reset_game(self):
        self.catcher_x = self.WIN_WIDTH // 2
        self.diamond_x = random.randint(self.diamond_size // 2, self.WIN_WIDTH - self.diamond_size // 2)
        self.diamond_y = self.WIN_HEIGHT - self.diamond_size
        self.diamond_speed = 150.0
        self.score = 0
        self.game_over = False
        self.paused = False
        self.catcher_color = (1.0, 1.0, 1.0)
        self.play_state = True
        self.random_diamond_color()
        print("Starting Over")
    
    def update(self):
        current_time = time.time()
        if self.last_update == 0:
            self.last_update = current_time
            return
        dt = current_time - self.last_update
        self.last_update = current_time
        if self.game_over or self.paused:
            return
        self.diamond_y -= self.diamond_speed * dt
        self.diamond_speed += 6 * dt

        diamond_box = {
            'x': self.diamond_x - self.diamond_size // 2,
            'y': self.diamond_y - self.diamond_size // 2,
            'width': self.diamond_size,
            'height': self.diamond_size
        }

        catcher_box = {
            'x': self.catcher_x - self.catcher_width // 2,
            'y': self.catcher_y - self.catcher_height // 2,
            'width': self.catcher_width,
            'height': self.catcher_height
        }

        if self.diamond_y < 0:
            self.game_over = True
            self.catcher_color = (1.0, 0.0, 0.0)
            print(f"Game Over. Your Final score: {self.score}")

        elif self.has_collided(diamond_box, catcher_box):
            self.score += 1
            print(f"Score: {self.score}")
            self.diamond_x = random.randint(self.diamond_size // 2, self.WIN_WIDTH - self.diamond_size // 2)
            self.diamond_y = self.WIN_HEIGHT - self.diamond_size
            self.diamond_speed = max(150.0, self.diamond_speed)
            self.random_diamond_color()

    def display(self):
        glClear(GL_COLOR_BUFFER_BIT)
        glColor3f(*self.catcher_color)
        self.draw_catcher()
        if not self.game_over:
            glColor3f(*self.diamond_color)
            self.draw_diamond(self.diamond_x, int(self.diamond_y), self.diamond_size)
        glColor3f(0.0, 0.8, 0.8)
        self.draw_ui_icons()
        glutSwapBuffers()

    def special_keys(self, key, x, y):
        if self.game_over or self.paused:
            return
        step = 20
        if key == GLUT_KEY_LEFT:
            self.catcher_x -= step
            if self.catcher_x - self.catcher_width // 2 < 0: #doesnot exceed screen
                self.catcher_x = self.catcher_width // 2
        elif key == GLUT_KEY_RIGHT:
            self.catcher_x += step
            if self.catcher_x + self.catcher_width // 2 > self.WIN_WIDTH:
                self.catcher_x = self.WIN_WIDTH - self.catcher_width // 2

    def mouse_click(self, button, state, x, y):
        mouse_y = self.WIN_HEIGHT - y
        if state == GLUT_DOWN:
            if (self.button_left_x - self.button_size // 2 <= x <= self.button_left_x + self.button_size // 2 and self.button_y - self.button_size // 2 <= mouse_y <= self.button_y + self.button_size // 2):
                self.reset_game() #L-r-b-top

            elif (self.button_pause_x - self.button_size // 2 <= x <= self.button_pause_x + self.button_size // 2 and 
                  self.button_y - self.button_size // 2 <= mouse_y <= self.button_y + self.button_size // 2): #Horizontal& Vertical#
                if not self.game_over:
                    self.paused = not self.paused
                    self.play_state = not self.paused

            elif (self.button_exit_x - self.button_size // 2 <= x <= self.button_exit_x + self.button_size // 2 and 
                  self.button_y - self.button_size // 2 <= mouse_y <= self.button_y + self.button_size // 2): #x,y cordinate
                print(f"Goodbye. Your final score: {self.score}")
                glutLeaveMainLoop()

    def idle(self):
        self.update()
        glutPostRedisplay()

    def init(self):
        glClearColor(0.0, 0.0, 0.0, 1.0)
        glPointSize(2)
        glMatrixMode(GL_PROJECTION)
        glLoadIdentity()
        gluOrtho2D(0, self.WIN_WIDTH, 0, self.WIN_HEIGHT)

    def start(self):
        glutInit(sys.argv)
        glutInitDisplayMode(GLUT_DOUBLE | GLUT_RGB)
        glutInitWindowSize(self.WIN_WIDTH, self.WIN_HEIGHT)
        glutInitWindowPosition(100, 100)
        glutCreateWindow(b"Catch The Diamonds")
        self.init()
        self.reset_game()
        glutDisplayFunc(self.display)
        glutSpecialFunc(self.special_keys)
        glutMouseFunc(self.mouse_click)
        glutIdleFunc(self.idle)
        self.last_update = time.time()
        glutMainLoop()

if __name__ == "__main__":
    Diamond_Catcher_Game().start()