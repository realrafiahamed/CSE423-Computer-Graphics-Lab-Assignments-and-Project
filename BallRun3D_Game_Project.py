from OpenGL.GL import *
from OpenGL.GLUT import *
from OpenGL.GLU import *
import random
import time
import math
import sys

#Game state
ball_x, ball_y, ball_z = 0.0, 0.5, 0.0
ball_radius = 0.5
base_ball_speed = 4.0
ball_speed = base_ball_speed #movemnet
segment_length = 10.0
num_segments = 10
segments = [i * segment_length for i in range(num_segments)]
obstacles = []
power_foods = []
enemies = []
ramps = []
bullets = []
ball_life = 10
game_over = False
score = 0
passed_obstacles = set()
last_time = time.time()
difficulty_level = 1
width_multiplier = 1.0
bullet_speed = 30.0
bullet_size = 0.2
has_weapon = False
weapon_duration = 30.0
weapon_start_time = 0
last_bullet_time = 0
bullet_interval = 0.2
boss_active = False
boss_health = 0
boss = None
running = True
ball_color = (0.7, 0.5, 0.9)  #Lavender/Purple for ball
road_color = (0.3, 0.3, 0.3)

#Jump and float mechanics
jump_height = 3
is_floating = False
float_start_time = 0
float_duration = 3.0
vy = 0.0
gravity = -9.8     
jump_strength = 8.0 

#Camera & Track Setting
camera_height = 2.0
camera_distance = 5.0
camera_offset_x = 0.0
track_half_width = 5.0
base_obstacle_size = 1.0
base_enemy_size = 0.8
camera_pos = (0, 200, 500)
camera_mode = 0  # 0 = fixed, 1 = follow

#Movement
move_speed = 5.0
move_left = False
move_right = False

#Protection state
is_protected = False
protection_timer = 0
protection_duration = 5.0

#Speed boost state
has_speed_boost = False
speed_boost_multiplier = 1.5
speed_boost_duration = 5.0
speed_boost_start_time = 0

#Cheat mode
cheat_mode = False
cheat_timer = 0
cheat_duration = 5.0

#Camera related variables
camera_eye = (0.0, 0.5 + camera_height, 0.0 - camera_distance)
look_at = (0.0, 0.5, 10.0)
up_vec = (0.0, 1.0, 0.0)
fovY = 60 
GRID_LENGTH = 2000 
rand_var = 423
window_width = 1000
window_height = 800

#Additional modes
is_first_person = False
is_shrinking = False
shrink_start_time = 0
shrink_duration = 5.0
is_day = True

#Road variables
road_length = 2000
road_width = 400

class Obstacle:
    def __init__(self, x, z, width_mult, obs_type='cube'):
        self.x = x
        self.z = z
        self.id = random.random() #identifier
        self.has_been_passed = False
        self.width = base_obstacle_size * width_mult
        self.depth = base_obstacle_size
        self.height = base_obstacle_size * random.uniform(1, 2)
        self.type = obs_type #cube, sphere, moving
        self.move_speed = 3.0 if self.type == 'moving' else 0 
        self.move_dir = random.choice([-1, 1]) #sideways
        self.is_moving = self.type == 'moving'

    def update(self, dt): #shift left right each frame
        if self.is_moving:
            self.x += self.move_speed * self.move_dir * dt
            if abs(self.x) > track_half_width - self.width / 2: #edge = rev dir
                self.move_dir *= -1

    def draw(self):
        glPushMatrix()
        glTranslatef(self.x, self.height / 2, self.z)
        glColor3f(0, 0, 1)
        if self.type in ['cube', 'moving']:
            half_w = self.width / 2
            half_h = self.height / 2
            half_d = self.depth / 2
            glBegin(GL_QUADS)
            glNormal3f(0, 0, 1)
            glVertex3f(-half_w, -half_h, half_d); glVertex3f(half_w, -half_h, half_d)
            glVertex3f(half_w, half_h, half_d); glVertex3f(-half_w, half_h, half_d) #front side
            glNormal3f(0, 0, -1)
            glVertex3f(-half_w, -half_h, -half_d); glVertex3f(half_w, -half_h, -half_d)
            glVertex3f(half_w, half_h, -half_d); glVertex3f(-half_w, half_h, -half_d) #Backside
            glNormal3f(0, 1, 0)
            glVertex3f(-half_w, half_h, -half_d); glVertex3f(half_w, half_h, -half_d)
            glVertex3f(half_w, half_h, half_d); glVertex3f(-half_w, half_h, half_d) #top facing
            glNormal3f(0, -1, 0)
            glVertex3f(-half_w, -half_h, -half_d); glVertex3f(half_w, -half_h, -half_d)
            glVertex3f(half_w, -half_h, half_d); glVertex3f(-half_w, -half_h, half_d) #Bottom Facing
            glNormal3f(-1, 0, 0)
            glVertex3f(-half_w, -half_h, -half_d); glVertex3f(-half_w, half_h, -half_d)
            glVertex3f(-half_w, half_h, half_d); glVertex3f(-half_w, -half_h, half_d) #left facing
            glNormal3f(1, 0, 0)
            glVertex3f(half_w, -half_h, -half_d); glVertex3f(half_w, half_h, -half_d)
            glVertex3f(half_w, half_h, half_d); glVertex3f(half_w, -half_h, half_d) #right facing
            glEnd() #draw cube
        elif self.type == 'sphere':
            gluSphere(gluNewQuadric(), self.width/2, 32, 32)
        glPopMatrix()

class Enemy:
    def __init__(self, x, z):
        self.x = x
        self.z = z
        self.size = base_enemy_size
        self.speed = 0.6
        self.phase = random.uniform(0, math.pi * 2) #pulsing animation starting phase

    def update(self, ball_x, ball_z, dt):
        dx = ball_x - self.x
        dz = ball_z - self.z
        dist = math.sqrt(dx**2 + dz**2)
        if dist > 0:
            self.x += (dx / dist) * self.speed * dt
            self.z += (dz / dist) * self.speed * dt

    def draw(self):
        glPushMatrix() #save transformation
        glTranslatef(self.x, self.size, self.z)
        glColor3f(1, 0, 0)
        r = self.size * (0.8 + 0.2 * math.sin(time.time()*2 + self.phase)) #pulsing math
        gluSphere(gluNewQuadric(), r, 32, 32)
        glPopMatrix()

class Ramp:
    def __init__(self, x, z):
        self.x = x
        self.z = z
        self.width = 3.0
        self.depth = 2.0
        self.height = 2.0

    def draw(self):
        glPushMatrix()
        glTranslatef(self.x, 0, self.z)
        glColor3f(0.5, 0.5, 0.5) #grey
        glBegin(GL_TRIANGLES)
        l_front = math.sqrt(self.depth**2 + self.height**2)
        glNormal3f(0, self.depth / l_front, self.height / l_front)
        glVertex3f(-self.width/2, 0, self.depth/2)
        glVertex3f(self.width/2, 0, self.depth/2)
        glVertex3f(0, self.height, -self.depth/2) #front triangle
        l_side = math.sqrt(self.height**2 + (self.width/2)**2)
        glNormal3f(self.height / l_side, -self.width/2 / l_side, 0)
        glVertex3f(-self.width/2, 0, self.depth/2)
        glVertex3f(-self.width/2, 0, -self.depth/2)
        glVertex3f(0, self.height, -self.depth/2) #left triangle
        glNormal3f(self.height / l_side, self.width/2 / l_side, 0)
        glVertex3f(self.width/2, 0, self.depth/2)
        glVertex3f(self.width/2, 0, -self.depth/2)
        glVertex3f(0, self.height, -self.depth/2) #right triangle
        glNormal3f(0, -1, 0)
        glVertex3f(-self.width/2, 0, self.depth/2)
        glVertex3f(self.width/2, 0, self.depth/2)
        glVertex3f(-self.width/2, 0, -self.depth/2)
        glVertex3f(self.width/2, 0, self.depth/2)
        glVertex3f(self.width/2, 0, -self.depth/2)
        glVertex3f(-self.width/2, 0, -self.depth/2) #bottom plane
        glEnd()
        glPopMatrix()

class PowerFood:
    def __init__(self, x, z, power_type='protection'):
        self.x = x
        self.z = z
        self.type = power_type

    def draw(self):
        glPushMatrix()
        glTranslatef(self.x, 0.3, self.z) #save the transformation
        if self.type == 'protection':
            glColor3f(1, 1, 0)
        elif self.type == 'speed':
            glColor3f(0, 1, 0)
        elif self.type == 'weapon':
            glColor3f(1, 0, 1)
        glutSolidSphere(0.3, 32, 32)
        glPopMatrix()

class Bullet:
    def __init__(self, x, z, y):
        self.x = x
        self.z = z + 1.0
        self.y = y
    def update(self, dt):
        self.z += bullet_speed * dt
    def draw(self):
        glPushMatrix()
        glTranslatef(self.x, self.y, self.z)
        glColor3f(1, 0.5, 0)
        glutSolidSphere(bullet_size, 10, 10)
        glPopMatrix()

class Boss:
    def __init__(self, z):
        self.x = 0
        self.z = z
        self.size = 3.0
        self.health = 5
        self.phase = 0

    def update(self, dt):
        self.phase += 3.0 * dt
        self.x = math.sin(self.phase) * track_half_width / 2
    def draw(self):
        glPushMatrix()
        glTranslatef(self.x, self.size, self.z)
        glColor3f(0.5, 0, 0.5)
        gluSphere(gluNewQuadric(), self.size, 50, 50)
        glPopMatrix()

def init():
    glEnable(GL_DEPTH_TEST)
    glEnable(GL_LIGHTING)
    glEnable(GL_LIGHT0)
    glEnable(GL_COLOR_MATERIAL)
    glMaterialfv(GL_FRONT_AND_BACK, GL_SPECULAR, (1.0, 1.0, 1.0, 1.0))
    glMaterialf(GL_FRONT_AND_BACK, GL_SHININESS, 50.0)
    glEnable(GL_FOG)
    glHint(GL_FOG_HINT, GL_NICEST)
    glFogi(GL_FOG_MODE, GL_LINEAR)
    glFogf(GL_FOG_START, 200.0)
    glFogf(GL_FOG_END, 2000.0)

def draw_text(x, y, text, font=GLUT_BITMAP_HELVETICA_18):
    glColor3f(1,1,1)
    glMatrixMode(GL_PROJECTION)
    glPushMatrix()
    glLoadIdentity()
    gluOrtho2D(0, window_width, 0, window_height)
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

def draw_ground():
    tile_size = 2.0
    num_tiles_x = int(2 * track_half_width / tile_size) + 1 #no of tiles
    num_tiles_z = int(GRID_LENGTH / tile_size) + 1 #length to cover
    glBegin(GL_QUADS)
    for i in range(-num_tiles_x // 2, num_tiles_x // 2 + 1):
        for j in range(-num_tiles_z // 2, num_tiles_z // 2 + 1):
            color = 0.2 if (i + j) % 2 == 0 else 0.3 #create checkboard pattern 
            glColor3f(color, color, color)
            x1 = i * tile_size
            x2 = (i + 1) * tile_size
            z1 = ball_z + j * tile_size
            z2 = ball_z + (j + 1) * tile_size #corner coordiantion of a tile
            glNormal3f(0, 1, 0)
            glVertex3f(x1, 0, z1)
            glVertex3f(x2, 0, z1)
            glVertex3f(x2, 0, z2)
            glVertex3f(x1, 0, z2)
    glEnd()

def draw_ball():
    glPushMatrix()
    glTranslatef(ball_x, ball_y, ball_z)

    if is_protected:
        glColor3f(1.0, 1.0, 0.0)  #Yellow for protection
    elif cheat_mode:
        if math.sin(time.time()*10) > 0: #flicker
            glColor3f(1.0, 0.0, 0.0)  #Red
        else:
            glColor3f(0.0, 0.0, 1.0)  #Blue
    else:
        glColor3f(*ball_color)
    glutSolidSphere(ball_radius, 32, 32)
    glPopMatrix()

def draw_road():
    glPushMatrix()
    glColor3f(*road_color)
    glBegin(GL_QUADS)
    glVertex3f(-road_width / 2, 0, -road_length / 2)
    glVertex3f(road_width / 2, 0, -road_length / 2)
    glVertex3f(road_width / 2, 0, road_length / 2)
    glVertex3f(-road_width / 2, 0, road_length / 2) #4 corners of road
    glEnd()
    glPopMatrix()

def display(): #rendering each frame
    global camera_pos, ball_z
    glClear(GL_COLOR_BUFFER_BIT | GL_DEPTH_BUFFER_BIT)
    glLoadIdentity()

    if camera_mode == 0: 
        gluLookAt(camera_pos[0], camera_pos[1], camera_pos[2],
                  0, 0, 0,
                  0, 1, 0)
    else: 
        gluLookAt(ball_x, ball_y + 100, ball_z + 300,
                  ball_x, ball_y, ball_z, 0, 1, 0)
    draw_road()
    draw_ball()
    glutSwapBuffers()

def draw_hud(): #score & other calc
    global window_width, window_height
    glMatrixMode(GL_PROJECTION)
    glPushMatrix()
    glLoadIdentity()
    gluOrtho2D(0, window_width, 0, window_height)
    glMatrixMode(GL_MODELVIEW)
    glPushMatrix()
    glLoadIdentity()
    glDisable(GL_LIGHTING)
    glDisable(GL_DEPTH_TEST)

    draw_text(10, window_height - 20, f"Game Score: {score}")
    draw_text(10, window_height - 40, f"Life Remaining: {ball_life}")

    if has_weapon:
        time_left = weapon_duration - (time.time() - weapon_start_time)
        draw_text(10, window_height - 60, f"Weapon: {time_left:.1f}s")
    if has_speed_boost:
        time_left = speed_boost_duration - (time.time() - speed_boost_start_time)
        draw_text(10, window_height - 80, f"Speed Boost: {time_left:.1f}s")

    if is_protected:
        draw_text(10, window_height - 100, f"Protected: {protection_timer:.1f}s")
    if boss_active:
        draw_text(10, window_height - 120, f"Boss Health: {boss_health}")
    if game_over:
        draw_text(window_width / 2 - 100, window_height / 2, "Game Over", GLUT_BITMAP_HELVETICA_18)

    glEnable(GL_LIGHTING)
    glEnable(GL_DEPTH_TEST)
    glPopMatrix()
    glMatrixMode(GL_PROJECTION)
    glPopMatrix()
    glMatrixMode(GL_MODELVIEW)

def generate_obstacles(z):
    num_obs = random.randint(1, 3 + difficulty_level)
    for p in range(num_obs):
        x = random.uniform(-track_half_width + base_obstacle_size, track_half_width - base_obstacle_size)
        obs_type = random.choice(['cube', 'sphere', 'moving'] if difficulty_level > 2 else ['cube', 'sphere'])
        obstacles.append(Obstacle(x, z + random.uniform(0, segment_length), width_multiplier, obs_type))

def generate_power_foods(z):
    if random.random() < 0.3: #30% chance
        x = random.uniform(-track_half_width, track_half_width)
        power_type = random.choice(['protection', 'speed', 'weapon'])
        power_foods.append(PowerFood(x, z + random.uniform(0, segment_length), power_type))

def generate_enemies(z):
    if difficulty_level > 1 and random.random() < 0.2 + difficulty_level * 0.05:
        x = random.uniform(-track_half_width, track_half_width)
        enemies.append(Enemy(x, z + random.uniform(0, segment_length)))

def generate_ramps(z):
    if random.random() < 0.1: #10% chnace
        x = random.uniform(-track_half_width + 1.5, track_half_width - 1.5)
        ramps.append(Ramp(x, z + random.uniform(0, segment_length)))

def activate_power(power_type):
    global is_protected, protection_timer, has_speed_boost, speed_boost_start_time, has_weapon, weapon_start_time
    if power_type == 'protection':
        is_protected = True
        protection_timer = protection_duration
    elif power_type == 'speed':
        has_speed_boost = True
        speed_boost_start_time = time.time()
    elif power_type == 'weapon':
        has_weapon = True
        weapon_start_time = time.time()

def check_collisions():
    global ball_life, game_over, score, boss_health, boss_active, vy

#Obstacles
    for obs in obstacles[:]:
        if abs(obs.x - ball_x) < (obs.width / 2 + ball_radius) and abs(obs.z - ball_z) < (obs.depth / 2 + ball_radius) and ball_y < (obs.height + ball_radius):
            if not cheat_mode and not is_protected:
                ball_life -= 1
                obstacles.remove(obs)
                if ball_life <= 0:
                    game_over = True
            else:
                obstacles.remove(obs)
                score += 1
    #Enemies
    for enemy in enemies[:]:
        dist = math.sqrt((enemy.x - ball_x)**2 + (enemy.z - ball_z)**2 + (enemy.size - ball_y)**2)
        if dist < enemy.size + ball_radius:
            if not cheat_mode and not is_protected:
                ball_life -= 1
                enemies.remove(enemy)
                if ball_life <= 0:
                    game_over = True
            else:
                enemies.remove(enemy)
                score += 5
    #Power foods
    new_power_foods = []
    for pf in power_foods:
        dist = math.sqrt((pf.x - ball_x)**2 + (pf.z - ball_z)**2)
        if dist < 0.3 + ball_radius:
            activate_power(pf.type)
        else:
            new_power_foods.append(pf)
    power_foods[:] = new_power_foods
    #Ramps
    for ramp in ramps[:]:
        if abs(ramp.x - ball_x) < (ramp.width / 2 + ball_radius) and abs(ramp.z - ball_z) < (ramp.depth / 2 + ball_radius) and ball_y < ramp.height: #horizontal + forward/backward
            vy = jump_strength
    # Boss
    if boss_active:
        dist = math.sqrt((boss.x - ball_x)**2 + (boss.z - ball_z)**2 + (boss.size - ball_y)**2)
        if dist < boss.size + ball_radius:
            if not is_protected and not cheat_mode:
                ball_life -= 2
                if ball_life <= 0:
                    game_over = True
            else:
                boss_health -= 1
                if boss_health <= 0:
                    boss_active = False
                    score += 50

def update_bullets(dt):
    global score, boss_health, boss_active
    new_bullets = []
    for bullet in bullets:
        bullet.update(dt)
        if bullet.z < ball_z + 100:
            hit_something = False
            # Check obstacles hit
            for obs in obstacles[:]:
                if abs(bullet.x - obs.x) < (bullet_size + obs.width / 2) and abs(bullet.z - obs.z) < (bullet_size + obs.depth / 2) and bullet.y < obs.height:
                    obstacles.remove(obs)
                    score += 2
                    hit_something = True
                    break
            if not hit_something:
                # Check enemies
                for enemy in enemies[:]:
                    dist = math.sqrt((bullet.x - enemy.x)**2 + (bullet.z - enemy.z)**2 + (bullet.y - enemy.size)**2)
                    if dist < bullet_size + enemy.size:
                        enemies.remove(enemy)
                        score += 5
                        hit_something = True
                        break
            if not hit_something and boss_active:
                # Check boss
                dist = math.sqrt((bullet.x - boss.x)**2 + (bullet.z - boss.z)**2 + (bullet.y - boss.size)**2)
                if dist < bullet_size + boss.size:
                    boss_health -= 1
                    hit_something = True
                    if boss_health <= 0:
                        boss_active = False
                        score += 50
            if not hit_something:
                new_bullets.append(bullet)
    bullets[:] = new_bullets

def cleanup_old_objects(): #far behind the player
    global obstacles, enemies, ramps, power_foods
    obstacles = [obs for obs in obstacles if ball_z < obs.z + 50]
    enemies = [e for e in enemies if ball_z < e.z + 50]
    ramps = [r for r in ramps if ball_z < r.z + 50]
    power_foods = [pf for pf in power_foods if ball_z < pf.z + 50]

def update_difficulty(): #dificulty
    global difficulty_level, ball_speed, width_multiplier
    difficulty_level = 1 + score // 50 #every 50 score
    ball_speed = base_ball_speed + (difficulty_level - 1) * 0.5
    width_multiplier = 1.0 + (difficulty_level - 1) * 0.1

def check_boss_activation():
    global boss_active, boss, boss_health
    if score // 100 > (difficulty_level - 1) and not boss_active:
        boss_active = True
        boss = Boss(ball_z + 50)
        boss_health = 5 + difficulty_level * 2

def update_logic():
    global last_time, ball_x, ball_z, ball_y, is_floating, float_start_time, is_protected, protection_timer, has_speed_boost, speed_boost_start_time, cheat_mode, cheat_timer, has_weapon, weapon_start_time, boss_active, camera_eye, look_at, score, running, ball_radius, is_shrinking, vy

    if game_over:
        running = False #stop
        return
    current_time = time.time()
    dt = current_time - last_time
    last_time = current_time #movement depends on time not fR

    #Update ball movement
    effective_speed = ball_speed
    if has_speed_boost:
        effective_speed *= speed_boost_multiplier
        if current_time - speed_boost_start_time > speed_boost_duration: #speed boost expires
            has_speed_boost = False
    ball_z += effective_speed * dt

    if move_left:
        ball_x -= move_speed * dt
    if move_right:
        ball_x += move_speed * dt
    ball_x = max(min(ball_x, track_half_width - ball_radius), -track_half_width + ball_radius) #moves ball left right boundaries

    # Jump and float
    if is_floating:
        ball_y = ball_radius + jump_height + math.sin(current_time * 2) * 0.5
        if current_time - float_start_time > float_duration:
            is_floating = False
    else:
        vy += gravity * dt #normal jump
        ball_y += vy * dt #vertical pos update
        if ball_y <= ball_radius: #touch ground
            ball_y = ball_radius
            if vy < 0:
                vy = 0
    #Update timers
    if is_protected:
        protection_timer -= dt
        if protection_timer <= 0:
            is_protected = False
    if cheat_mode:
        cheat_timer -= dt
        if cheat_timer <= 0:
            cheat_mode = False
    if has_weapon:
        if current_time - weapon_start_time > weapon_duration:
            has_weapon = False
    if is_shrinking:
        ball_radius = 0.25
        if current_time - shrink_start_time > shrink_duration:
            is_shrinking = False
            ball_radius = 0.5

    #Update objects
    for obs in obstacles:
        obs.update(dt)
    for enemy in enemies:
        enemy.update(ball_x, ball_z, dt)
    if boss_active:
        boss.update(dt)
        if ball_z > boss.z + boss.size * 2:
            boss_active = False

    #Generate new segments
    while segments and ball_z > segments[0] + segment_length:
        passed_segment = segments.pop(0)
        segments.append(segments[-1] + segment_length)
        generate_obstacles(segments[-1])
        generate_power_foods(segments[-1])
        generate_enemies(segments[-1])
        generate_ramps(segments[-1])
        score += 10  #Bonus for passing segment

    #Collisions and updates
    check_collisions()
    update_bullets(dt)
    cleanup_old_objects()
    update_difficulty()
    check_boss_activation()

    #Update camera
    if is_first_person:
        camera_eye = (ball_x, ball_y + 0.5, ball_z + 0.5) #balls head
        look_at = (ball_x, ball_y + 0.5, ball_z + 100) #look ahed
    else:
        camera_eye = (ball_x + camera_offset_x, ball_y + camera_height, ball_z - camera_distance)
        look_at = (ball_x, ball_y, ball_z + 10) #focus on ball

def draw_shapes(): #renderer
    draw_ground()
    draw_ball()
    for obs in obstacles:
        obs.draw()
    for enemy in enemies:
        enemy.draw()
    for ramp in ramps:
        ramp.draw()
    for pf in power_foods:
        pf.draw()
    for bullet in bullets:
        bullet.draw()
    if boss_active:
        boss.draw()

def reset_game():
    global ball_x, ball_y, ball_z, ball_speed, segments, obstacles, power_foods, enemies, ramps, bullets, ball_life, game_over, score, passed_obstacles, last_time, difficulty_level, width_multiplier, has_weapon, weapon_start_time, last_bullet_time, boss_active, boss_health, boss, running, is_floating, float_start_time, move_left, move_right, is_protected, protection_timer, has_speed_boost, speed_boost_start_time, cheat_mode, cheat_timer, camera_eye, look_at, camera_offset_x, is_first_person, is_shrinking, shrink_start_time, is_day, vy
    ball_x, ball_y, ball_z = 0.0, 0.5, 0.0
    ball_speed = base_ball_speed
    segments = [i * segment_length for i in range(num_segments)]
    obstacles = []
    power_foods = []
    enemies = []
    ramps = []
    bullets = []
    ball_life = 10
    game_over = False
    score = 0
    passed_obstacles = set()
    last_time = time.time()
    difficulty_level = 1
    width_multiplier = 1.0
    has_weapon = False
    weapon_start_time = 0
    last_bullet_time = 0
    boss_active = False
    boss_health = 0
    boss = None
    running = True
    is_floating = False
    float_start_time = 0
    move_left = False
    move_right = False
    is_protected = False
    protection_timer = 0
    has_speed_boost = False
    speed_boost_start_time = 0
    cheat_mode = False
    cheat_timer = 0
    camera_eye = (0.0, 0.5 + camera_height, 0.0 - camera_distance)
    look_at = (0.0, 0.5, 10.0)
    camera_offset_x = 0.0
    is_first_person = False
    is_shrinking = False
    shrink_start_time = 0
    is_day = True
    vy = 0.0
    for z in segments:
        generate_obstacles(z)
        generate_power_foods(z)
        generate_enemies(z)
        generate_ramps(z)

def keyboardListener(key, x, y):
    global move_left, move_right, is_floating, float_start_time, last_bullet_time, cheat_mode, cheat_timer, is_day, vy
    if key == b'a' or key == b'A':
        move_right = True
    elif key == b'd' or key == b'D':
        move_left = True
    elif key == b' ':
        if ball_y <= ball_radius + 0.001:
            vy = jump_strength
    elif key == b'f' or key == b'F':
        if not is_floating:
            is_floating = True
            float_start_time = time.time()
    elif key == b's' or key == b'S':
        if has_weapon:
            current_time = time.time()
            if current_time - last_bullet_time > bullet_interval:
                bullets.append(Bullet(ball_x, ball_z, ball_y))
                last_bullet_time = current_time
    elif key == b'n' or key == b'N':
        is_day = False
    elif key == b'c' or key == b'C':
        cheat_mode = True
        cheat_timer = cheat_duration
    elif key == b'r' or key == b'R':
        if game_over:
            reset_game()
    elif key == b'w' or key == b'W':
        is_day = True

def keyboard_up(key, x, y):
    global move_left, move_right
    if key == b'a' or key == b'A':
        move_right = False
    elif key == b'd' or key == b'D':
        move_left = False

def specialKeyListener(key, x, y):
    global camera_offset_x, camera_height
    step = 0.25
    max_offset = 4.5
    if key == GLUT_KEY_LEFT:
        camera_offset_x = max(camera_offset_x - step, -max_offset)
    if key == GLUT_KEY_RIGHT:
        camera_offset_x = min(camera_offset_x + step,  max_offset)
    if key == GLUT_KEY_UP:
        camera_height += 1
    if key == GLUT_KEY_DOWN:
        camera_height -= 1
    camera_height = max(min(camera_height, 30), 1)

def mouseListener(button, state, x, y):
    global is_first_person, is_shrinking, shrink_start_time
    if button == GLUT_LEFT_BUTTON and state == GLUT_DOWN:
        if not is_shrinking:
            is_shrinking = True
            shrink_start_time = time.time()
    if button == GLUT_RIGHT_BUTTON and state == GLUT_DOWN:
        is_first_person = not is_first_person

def setupCamera():
    glMatrixMode(GL_PROJECTION)
    glLoadIdentity()
    aspect = window_width / window_height
    gluPerspective(fovY, aspect, 0.1, 3000)
    glMatrixMode(GL_MODELVIEW)
    glLoadIdentity()
    gluLookAt(camera_eye[0], camera_eye[1], camera_eye[2],
              look_at[0], look_at[1], look_at[2],
              up_vec[0], up_vec[1], up_vec[2])

def reshape(w, h):
    if h == 0:
        h = 1
    aspect = w / h
    glViewport(0, 0, w, h)
    glMatrixMode(GL_PROJECTION)
    glLoadIdentity()
    gluPerspective(fovY, aspect, 0.1, 3000)
    glMatrixMode(GL_MODELVIEW)

def idle():
    if running:
        update_logic()
    glutPostRedisplay()

def showScreen():
    if is_day:
        glClearColor(0.5, 0.7, 1.0, 1.0)
        fog_color = (0.5, 0.7, 1.0, 1.0)
        ambient = (0.2, 0.2, 0.2, 1.0)
        diffuse = (0.8, 0.8, 0.8, 1.0)
    else:
        glClearColor(0.0, 0.0, 0.1, 1.0)
        fog_color = (0.0, 0.0, 0.1, 1.0)
        ambient = (0.05, 0.05, 0.05, 1.0)
        diffuse = (0.2, 0.2, 0.2, 1.0)
    glFogfv(GL_FOG_COLOR, fog_color)
    glLightfv(GL_LIGHT0, GL_AMBIENT, ambient)
    glLightfv(GL_LIGHT0, GL_DIFFUSE, diffuse)
    glLightfv(GL_LIGHT0, GL_SPECULAR, (1.0, 1.0, 1.0, 1.0))

    glClear(GL_COLOR_BUFFER_BIT | GL_DEPTH_BUFFER_BIT)
    glLoadIdentity()
    glViewport(0, 0, window_width, window_height)
    setupCamera()
    light_pos = (ball_x, 10.0, ball_z + 10.0, 1.0)
    glLightfv(GL_LIGHT0, GL_POSITION, light_pos)
    draw_shapes()
    draw_hud()
    glutSwapBuffers()

def main():
    random.seed(rand_var)
    glutInit(sys.argv)
    glutInitDisplayMode(GLUT_DOUBLE | GLUT_RGB | GLUT_DEPTH)
    glutInitWindowSize(window_width, window_height)
    glutInitWindowPosition(0, 0)
    wind = glutCreateWindow(b"Ball Runner Game")
    init()
    for z in segments:
        generate_obstacles(z)
        generate_power_foods(z)
        generate_enemies(z)
        generate_ramps(z)

    glutDisplayFunc(showScreen)
    glutReshapeFunc(reshape)
    glutKeyboardFunc(keyboardListener)
    glutKeyboardUpFunc(keyboard_up)
    glutSpecialFunc(specialKeyListener)
    glutMouseFunc(mouseListener)
    glutIdleFunc(idle)
    glutMainLoop()

if __name__ == "__main__":
    main()