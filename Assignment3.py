from OpenGL.GL import *
from OpenGL.GLUT import *
from OpenGL.GLU import *
import math
import random

class ShootingGame: 
    def __init__(self): 
        self.WINDOW_W, self.WINDOW_H = 1000, 800 
        self.ASPECT = self.WINDOW_W / self.WINDOW_H 
        self.fovY = 116  #vertical_view
        self.GRID_LENGTH = 600  #gamegrid_length
        self.TILE = 60
        self.WALL_H = 80  #boundarywalls
        self.player_pos = [0.0, 0.0]
        self.player_face_deg = 0.0
        self.player_speed = 6.0
        self.turn_speed = 4.0 
        self.camera_orbit_deg = 270 #defultview
        self.camera_height = 500
        self.camera_radius = 500
        self.first_person = False
        self.cheat_mode = False
        self.cheat_vision_follow = False #autoaim
        self.bullets = []
        self.bullet_speed = 5.0
        self.bullet_size = 10
        self.bullet_cooldown = 0
        self.bullets_fired = 0  #fire count
        self.missed = 0  #miss bullet
        self.enemies = []
        self.enemy_count = 5
        self.enemy_speed = 0.06  # movement of enemies
        self.enemy_base_r = 22  #enemy base size
        self.score = 0
        self.life = 5  # remaining live
        self.game_over = False
        self.frame = 0
        self.MUZZLE_FORWARD = 125.0
        self.MUZZLE_SIDE = 18.0
        self.reset_game()

    def clamp(self, v, a, b):  #walk within boundary
        return max(a, min(b, v))

    def deg_to_vec(self, deg): #point anywhere
        r = math.radians(deg)
        return math.sin(r), math.cos(r)
    def fwd_vec(self, deg): #tells move forward
        r = math.radians(deg)
        return math.sin(r), math.cos(r)
    def right_vec(self, deg): #tells move right
        r = math.radians(deg)
        return math.cos(r), -math.sin(r)

    def dist2(self, x1, y1, x2, y2): #bullet/enemy collision distance
        dx, dy = x1 - x2, y1 - y2
        return dx*dx + dy*dy

    def spawn_enemy(self):  #new enemy random pos
        r = self.GRID_LENGTH - 80  # distance from center
        ang = random.uniform(0, 360)
        return {"x": r*math.cos(math.radians(ang)), 
                "y": r*math.sin(math.radians(ang)), 
                "base_r": self.enemy_base_r,
                "phase": random.uniform(0, math.pi * 2)} #pulsing animation

    def reset_game(self):
        self.player_pos = [0.0, 0.0]
        self.player_face_deg = 0.0
        self.bullets = []
        self.enemies = []
        for count in range(self.enemy_count): #new enemies random pos
            new_enemy = self.spawn_enemy()
            self.enemies.append(new_enemy)
        self.score = 0
        self.life = 5
        self.missed = 0
        self.bullets_fired = 0
        self.game_over = False
        self.frame = 0
        self.bullet_cooldown = 0
        self.cheat_vision_follow = False
        print("Game Reset -> Life:", self.life, "Score:", self.score, "Missed:", self.missed)

    def draw_text(self, x, y, text, font=GLUT_BITMAP_HELVETICA_18):
        glColor3f(1,1,1) #white
        glMatrixMode(GL_PROJECTION)
        glPushMatrix(); glLoadIdentity()  # save and reset
        gluOrtho2D(0, self.WINDOW_W, 0, self.WINDOW_H)  # 2D ortho with window size
        glMatrixMode(GL_MODELVIEW)
        glPushMatrix(); glLoadIdentity()
        glRasterPos2f(x, y)  # set position
        for ch in text:
            glutBitmapCharacter(font, ord(ch))
        glPopMatrix()
        glMatrixMode(GL_PROJECTION)
        glPopMatrix()
        glMatrixMode(GL_MODELVIEW)

    def draw_cuboid(self, w, h, d):
        hw, hh, hd = w/2, h/2, d/2 
        glBegin(GL_QUADS)
        glVertex3f(-hw,-hh, hd); glVertex3f(hw,-hh, hd); glVertex3f(hw,hh, hd); glVertex3f(-hw,hh, hd) #top face
        glVertex3f(-hw,-hh,-hd); glVertex3f(-hw,hh,-hd); glVertex3f(hw,hh,-hd); glVertex3f(hw,-hh,-hd) #bottom 
        glVertex3f(-hw, hh,-hd); glVertex3f(hw, hh,-hd); glVertex3f(hw, hh, hd); glVertex3f(-hw, hh, hd) #front   
        glVertex3f(-hw,-hh,-hd); glVertex3f(-hw,-hh, hd); glVertex3f(hw,-hh, hd); glVertex3f(hw,-hh,-hd) #back   
        glVertex3f(-hw,-hh,-hd); glVertex3f(-hw, hh,-hd); glVertex3f(-hw, hh, hd); glVertex3f(-hw,-hh, hd) #left    
        glVertex3f(hw,-hh,-hd); glVertex3f(hw,-hh, hd); glVertex3f(hw, hh, hd); glVertex3f(hw, hh,-hd) #right 
        glEnd() 

    def draw_checker_floor(self):  
        n = int((self.GRID_LENGTH*2)//self.TILE) #tiles in floor
        glPushMatrix() 
        row = 0
        while row < n:  #loop rows
            col = 0
            while col < n: #loop cols
                x0 = -self.GRID_LENGTH + row * self.TILE  
                y0 = -self.GRID_LENGTH + col * self.TILE #bottom left axis
                if (row + col) % 2 == 0:  # alternate colors
                    glColor3f(1,1,1)
                else:
                    glColor3f(0.75,0.65,0.95) #purple
                glBegin(GL_QUADS)
                glVertex3f(x0, y0, 0); glVertex3f(x0+self.TILE, y0, 0) #btm left, btm-right
                glVertex3f(x0+self.TILE, y0+self.TILE, 0); glVertex3f(x0, y0+self.TILE, 0) #top-right, top-left
                glEnd()
                col += 1
            row += 1
        glPopMatrix()

    def draw_walls(self): #boundary walls
        glPushMatrix(); glColor3f(0,1,1); glTranslatef(0, self.GRID_LENGTH+5, self.WALL_H/2); self.draw_cuboid(self.GRID_LENGTH*2+10,10,self.WALL_H); glPopMatrix()
        glPushMatrix(); glColor3f(0,0,1); glTranslatef(0, -self.GRID_LENGTH-5, self.WALL_H/2); self.draw_cuboid(self.GRID_LENGTH*2+10,10,self.WALL_H); glPopMatrix()
        glPushMatrix(); glColor3f(0,1,0); glTranslatef(self.GRID_LENGTH+5, 0, self.WALL_H/2); glRotatef(90,0,0,1); self.draw_cuboid(self.GRID_LENGTH*2+10,10,self.WALL_H); glPopMatrix()
        glPushMatrix(); glColor3f(0.7,0,0.7); glTranslatef(-self.GRID_LENGTH-5, 0, self.WALL_H/2); glRotatef(90,0,0,1); self.draw_cuboid(self.GRID_LENGTH*2+10,10,self.WALL_H); glPopMatrix()

    def draw_player(self):  #player
        if not self.first_person: 
            glColor3f(0.4,0.6,0.3); glPushMatrix(); glTranslatef(0,0,45); self.draw_cuboid(40,30,70); glPopMatrix() #body
            glColor3f(0,0,0); glPushMatrix(); glTranslatef(0,0,90); gluSphere(gluNewQuadric(), 20, 12, 12); glPopMatrix() #head
            glColor3f(1.0,0.9,0.8); glPushMatrix(); glTranslatef(-22,0,62); gluSphere(gluNewQuadric(), 11, 10, 10); glPopMatrix() #left shoulder
            glPushMatrix(); glTranslatef(22,0,62); gluSphere(gluNewQuadric(), 11, 10, 10); glPopMatrix() #right shoulder

        glColor3f(0,0,1)  #legs
        for sgn in (-1,1):
            glPushMatrix(); glTranslatef(12*sgn,-5,50); glRotatef(180,0,1,0); gluCylinder(gluNewQuadric(), 10,5,50,10,1); glPopMatrix()
        
        glPushMatrix()  #arms&gun group
        glTranslatef(0,0,60)
        glRotatef(-self.player_face_deg,0,0,1)

        if self.first_person:  # adjust for view
            glTranslatef(10,-6,0)

        glColor3f(0.9,0.85,0.8)  #arms
        glPushMatrix(); glTranslatef(-18,0,0); glRotatef(-90,1,0,0); gluCylinder(gluNewQuadric(), 5,5,30,10,1); glPopMatrix()
        glPushMatrix(); glTranslatef( 18,0,0); glRotatef(-90,1,0,0); gluCylinder(gluNewQuadric(), 5,5,45,10,1); glPopMatrix()

        glColor3f(0.9,0.85,0.8)  #hands
        glPushMatrix(); glTranslatef(-18,30,0); gluSphere(gluNewQuadric(), 7, 10, 10); glPopMatrix()
        glPushMatrix(); glTranslatef(18,45,0); gluSphere(gluNewQuadric(), 7, 10, 10); glPopMatrix()

        glColor3f(0.85,0.85,0.88)  #gunbody
        glPushMatrix(); glTranslatef(18,71,0); self.draw_cuboid(12,52,12); glPopMatrix()

        glColor3f(0.2,0.2,0.2) #barrel
        glPushMatrix()
        glTranslatef(18, 97, 0)
        glRotatef(-90,1,0,0)
        gluCylinder(gluNewQuadric(), 4.5, 4.5, 30, 10, 1)
        glPopMatrix()

        glColor3f(1,0.2,0.1) #tip
        glPushMatrix(); glTranslatef(18,127,0); gluSphere(gluNewQuadric(), 3.8, 8, 8); glPopMatrix()
        glPopMatrix()

    def draw_enemy(self, e):  #draw one enemy
        r = e["base_r"] * (0.7 + 0.3*abs(math.sin(self.frame*0.07 + e["phase"])))  #pulsing
        glPushMatrix()
        glTranslatef(e["x"], e["y"], r)
        glColor3f(1,0,0)
        gluSphere(gluNewQuadric(), r, 14, 14) #main body as sphere
        head_r = r * 0.45
        glTranslatef(0, 0, r*0.95 + head_r)
        glColor3f(0,0,0)
        gluSphere(gluNewQuadric(), head_r, 10, 10)
        glPopMatrix()

    def draw_bullet(self, b):  # draw one bullet
        glPushMatrix(); glTranslatef(b["x"], b["y"], 60); glColor3f(1,0,0); self.draw_cuboid(self.bullet_size, self.bullet_size, self.bullet_size); glPopMatrix()

    def setupCamera(self):  #camera view
        glMatrixMode(GL_PROJECTION); glLoadIdentity()
        gluPerspective(self.fovY, self.ASPECT, 0.1, 1500) #near and far render point
        glMatrixMode(GL_MODELVIEW); glLoadIdentity()
        
        if self.first_person: #perspective
            fx,fy = self.deg_to_vec(self.player_face_deg) #players face
            eyeX = self.player_pos[0]; eyeY = self.player_pos[1]; eyeZ = 80 #camera location
            
            if self.cheat_mode and self.cheat_vision_follow:
                best = None; bestd = math.inf #initialize
                for e in self.enemies:
                    dx = e["x"] - eyeX
                    dy = e["y"] - eyeY
                    d = (dx*dx + dy*dy) ** 0.5
                    if d < bestd:
                        bestd = d; best = e
                if best:
                    centerX = eyeX + (best["x"] - eyeX) *0.85 #nearest enemy-eyes
                    centerY = eyeY + (best["y"] - eyeY) *0.85
                    centerZ = 60
                else:
                    centerX = eyeX + fx*200; centerY = eyeY + fy*200; centerZ = 60
            else:
                centerX = eyeX + fx*200; centerY = eyeY + fy*200; centerZ = 60
            gluLookAt(eyeX,eyeY,eyeZ, centerX,centerY,centerZ, 0,0,1) #draw command 
        else:
            az = math.radians(self.camera_orbit_deg)
            x = math.cos(az)*self.camera_radius
            y = math.sin(az)*self.camera_radius
            z = self.camera_height
            gluLookAt(x,y,z, 0,0,0, 0,0,1)

    def keyboardListener(self, key, x, y):
        if self.game_over:
            if key == b'r': self.reset_game()
            return
        if key == b'w':
            fx,fy = self.deg_to_vec(self.player_face_deg)
            self.player_pos[0] += fx*self.player_speed; self.player_pos[1] += fy*self.player_speed
            self.player_pos[0] = self.clamp(self.player_pos[0], -self.GRID_LENGTH+30, self.GRID_LENGTH-30)
            self.player_pos[1] = self.clamp(self.player_pos[1], -self.GRID_LENGTH+30, self.GRID_LENGTH-30) 
        if key == b's':
            fx,fy = self.deg_to_vec(self.player_face_deg)
            self.player_pos[0] -= fx*self.player_speed; self.player_pos[1] -= fy*self.player_speed
            self.player_pos[0] = self.clamp(self.player_pos[0], -self.GRID_LENGTH+30, self.GRID_LENGTH-30)
            self.player_pos[1] = self.clamp(self.player_pos[1], -self.GRID_LENGTH+30, self.GRID_LENGTH-30)
        if key == b'a':
            self.player_face_deg = (self.player_face_deg - self.turn_speed) % 360
        if key == b'd':
            self.player_face_deg = (self.player_face_deg + self.turn_speed) % 360
        if key == b'c':
            self.cheat_mode = not self.cheat_mode
            if not self.cheat_mode:
                self.cheat_vision_follow = False
            print("Cheat mode:", self.cheat_mode)
        if key == b'v':
            if self.cheat_mode:
                if not self.first_person:
                    self.first_person = True
                self.cheat_vision_follow = not self.cheat_vision_follow
                print("V pressed -> first_person:", self.first_person, "cheat_vision_follow:", self.cheat_vision_follow)
        if key == b'r':
            self.reset_game()

    def specialKeyListener(self, key, x, y): 
        if key == GLUT_KEY_LEFT: self.camera_orbit_deg -= 3
        if key == GLUT_KEY_RIGHT: self.camera_orbit_deg += 3
        if key == GLUT_KEY_UP: self.camera_height += 15
        if key == GLUT_KEY_DOWN: self.camera_height = max(60, self.camera_height-15)

    def mouseListener(self, button, state, x, y):
        if button == GLUT_LEFT_BUTTON and state == GLUT_DOWN:
            self.try_fire()
        if button == GLUT_RIGHT_BUTTON and state == GLUT_DOWN:
            self.first_person = not self.first_person
            print("First person:", self.first_person)

    def try_fire(self):  #fire a bullet
        if self.game_over or self.bullet_cooldown > 0: 
            return
        fx, fy = self.fwd_vec(self.player_face_deg) #pointing forward
        rx, ry = self.right_vec(self.player_face_deg) #bitright
        bx = self.player_pos[0] + fx*self.MUZZLE_FORWARD + rx*self.MUZZLE_SIDE #bx, by where bullet spawns
        by = self.player_pos[1] + fy*self.MUZZLE_FORWARD + ry*self.MUZZLE_SIDE
        self.bullets.append({"x":bx, "y":by, "deg":self.player_face_deg})
        self.bullet_cooldown = 6 #frames 
        self.bullets_fired += 1
        print(f"Player Bullet Fired. Remaining player life: {self.life}  Bullets Missed: {self.missed}")

    def update_bullets(self):
        new = []
        for b in self.bullets:
            fx, fy = self.fwd_vec(b["deg"]) #angle of bullet
            b["x"] += fx*self.bullet_speed  #how far horizontally
            b["y"] += fy*self.bullet_speed
            if abs(b["x"]) > self.GRID_LENGTH or abs(b["y"]) > self.GRID_LENGTH:
                self.missed += 1
                print("Bullet missed:", self.missed)
            else:
                new.append(b)
        self.bullets[:] = new #keep valid bullets
        if self.missed >= 10:
            self.end_game()

    def update_enemies(self):
        for idx in range(len(self.enemies)):
            e = self.enemies[idx]
            dx = self.player_pos[0] - e["x"]
            dy = self.player_pos[1] - e["y"]
            d = (dx**2 + dy**2) ** 0.5
            e["x"] += self.enemy_speed * dx/d
            e["y"] += self.enemy_speed * dy / d
            if d < 35:
                self.life -= 1
                print("Player hit! Remaining life:", self.life)
                self.enemies[idx] = self.spawn_enemy()
                if self.life <= 0: self.end_game()

    def handle_hits(self):
        remove_b = set()
        for b_idx in range(len(self.bullets)):
            b = self.bullets[b_idx]
            for e_idx in range(len(self.enemies)):
                e = self.enemies[e_idx]
                r = e["base_r"]*1.1
                if self.dist2(b["x"],b["y"],e["x"],e["y"]) <= (r+self.bullet_size*0.5)**2:
                    self.score += 1
                    remove_b.add(b_idx)
                    self.enemies[e_idx] = self.spawn_enemy()
                    break

        new_bullets = []
        for idx in range(len(self.bullets)): 
            if idx not in remove_b:  
                new_bullets.append(self.bullets[idx])
        self.bullets = new_bullets 

    def line_of_sight_fire(self):  #autoaim cheat
        if self.game_over: 
            return
        fx,fy = self.deg_to_vec(self.player_face_deg) #player looking
        px,py = self.player_pos[0], self.player_pos[1] #player position
        for e in self.enemies:
            vx, vy = e["x"]-px, e["y"]-py #player enemy dstnc
            dot = fx*vx + fy*vy #if enemy front (vector multiply)
            if dot <= 0:
                continue
            d2 = vx*vx + vy*vy #otivuj
            perp2 = d2 - dot*dot
            curr_r = e["base_r"] * (0.7 + 0.3*abs(math.sin(self.frame*0.07 + e["phase"])))
            hit_r = curr_r + self.bullet_size / 2
            if perp2 < hit_r * hit_r:
                self.try_fire()
                break

    def end_game(self):
        self.game_over = True
        print("GAME OVER. Press R to restart. Final Score:", self.score)

    def idle(self): #updates every frame
        if not self.game_over:
            if self.bullet_cooldown > 0: self.bullet_cooldown -= 1
            if self.cheat_mode:
                self.player_face_deg = (self.player_face_deg + 3.0) % 360 #rotates the player
                self.line_of_sight_fire() #fires bullet in front
            self.update_bullets()
            self.update_enemies()
            self.handle_hits()
        self.frame += 1
        glutPostRedisplay()

    def showScreen(self):
        glClear(GL_COLOR_BUFFER_BIT | GL_DEPTH_BUFFER_BIT)
        glViewport(0,0,self.WINDOW_W,self.WINDOW_H)
        self.setupCamera()
        self.draw_checker_floor()
        self.draw_walls()
        for e in self.enemies: 
            self.draw_enemy(e)
        for b in self.bullets: 
            self.draw_bullet(b)

        glPushMatrix()
        glTranslatef(self.player_pos[0], self.player_pos[1], 0)
        if self.game_over:
            glRotatef(-90, 1, 0, 0) #lay down player
        self.draw_player()
        glPopMatrix()

        self.draw_text(10, self.WINDOW_H-30, f"Player Life Remaining: {self.life}")
        self.draw_text(10, self.WINDOW_H-60, f"Game Score: {self.score}")
        self.draw_text(10, self.WINDOW_H-90, f"Player Bullet Missed: {self.missed}")
        if self.game_over: self.draw_text(self.WINDOW_W//2-80, self.WINDOW_H-30, "GAME OVER - Press R to Restart")
        if self.cheat_mode: self.draw_text(self.WINDOW_W-260, self.WINDOW_H-30, "[CHEAT MODE ON]")
        self.draw_text(10,40, "")
        self.draw_text(10,20, "")
        glutSwapBuffers()

    def init_gl(self):
        glClearColor(0,0,0,1)
        glEnable(GL_DEPTH_TEST)

    def run(self):
        glutInit()
        glutInitDisplayMode(GLUT_DOUBLE | GLUT_RGB | GLUT_DEPTH)
        glutInitWindowSize(self.WINDOW_W, self.WINDOW_H); glutInitWindowPosition(0,0)
        glutCreateWindow(b"Shooting Game - Enemies, Cheat, Rotate & POV")
        self.init_gl()
        glutDisplayFunc(self.showScreen)
        glutKeyboardFunc(self.keyboardListener)
        glutSpecialFunc(self.specialKeyListener)
        glutMouseFunc(self.mouseListener)
        glutIdleFunc(self.idle)
        glutMainLoop()

if __name__ == "__main__":
    game = ShootingGame()
    game.run()