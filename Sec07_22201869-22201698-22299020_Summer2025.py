from OpenGL.GL import *
from OpenGL.GLUT import *
from OpenGL.GLU import *
import math
import random
import time


#making the enemy ships
enemies = []
enemy_count = 3
enemy_min_dist = 100
enemy_speed = 0.05
enemy_fire_rate = 1.0 #enemy shot er majhe somoi
enemy_bullets = []

#making the sea monsters
sea_monsters = []
monster_count = 3
monster_min_dist = 150

#gamers
player_x = 0.0
player_y = 0.0
player_z = 0.5
player_rot = 0.0
player_dead = False
player_health = 25
max_health = 25
fire_rate = 1.0 #firing er majhe somoi (the higher the slower)
last_fire_time = 0.0

#keeping the scores and missed counts
missed_bullets = 0
max_missed_bullets = 10
game_score = 0

#creating the bullets
bullets = []
bullet_speed = 5
bullet_size = 20
enemy_bullet_speed = 0.25

#making the cheat mode
cheat_mode = False
auto_camera = False
invincible_mode = False
sinking_progress = 0.0
sinking_started = False

#camera setup
fovY = 120
camera_radius = 700
camera_angle = 0
camera_height = 500
camera_mode = 0

#size of the sea
SQUARE_SIZE = 90
ROWS, COLS = 13, 13
BOARD_WIDTH = ROWS * SQUARE_SIZE
BOARD_HEIGHT = COLS * SQUARE_SIZE
board_limit = 585

#burying the treasure
treasure = None
treasure_size = 15
treasure_min_dist = 50 

#morale of the crew
player_morale = 50 #starting morale
max_morale = 100
min_morale = 0


water_level = 10

def closest_enemy_to_player():
    if not enemies:
        return None
    best = None
    best_d2 = 9999999999999999
    for e in enemies:
        dx = e["x"] - player_x
        dy = e["y"] - player_y
        d2 = dx*dx + dy*dy
        if d2 < best_d2:
            best_d2 = d2
            best = e
    return best

def setupCamera():
    glMatrixMode(GL_PROJECTION)
    glLoadIdentity()
    gluPerspective(fovY, 1.25, 0.1, 1500)
    glMatrixMode(GL_MODELVIEW)
    glLoadIdentity()

    global camera_mode

    if camera_mode == 0:
        angle_rad = math.radians(camera_angle)
        camera_x_axis = camera_radius * math.cos(angle_rad)
        camera_y_axis = camera_radius * math.sin(angle_rad)
        camera_z_axis = camera_height
        gluLookAt(camera_x_axis, camera_y_axis, camera_z_axis,
                  0, 0, 0,
                  0, 0, 1)
    else:
        rad = math.radians(player_rot)
        player_body_height = 50
        player_head_radius = 20

        camera_z_axis = player_z + player_body_height + player_head_radius * 0.8
        offset_forward = player_head_radius + 5
        camera_x_axis = player_x + math.cos(rad) * offset_forward
        camera_y_axis = player_y + math.sin(rad) * offset_forward

        look_distance = 50
        look_x = camera_x_axis + math.cos(rad) * look_distance
        look_y = camera_y_axis + math.sin(rad) * look_distance
        look_z = camera_z_axis

        if cheat_mode and auto_camera:
            e = closest_enemy_to_player()
            if e is not None:
                look_x, look_y, look_z = e["x"], e["y"], e["z"] + 10

        gluLookAt(camera_x_axis, camera_y_axis, camera_z_axis,
                  look_x, look_y, look_z,
                  0, 0, 1)

def idle():
    glutPostRedisplay()

def drawWater():
    glColor4f(0.0, 0.3, 0.6, 0.7) #panir nil rong
    glBegin(GL_QUADS)
    glVertex3f(-board_limit, -board_limit, water_level)
    glVertex3f(board_limit, -board_limit, water_level)
    glVertex3f(board_limit, board_limit, water_level)
    glVertex3f(-board_limit, board_limit, water_level)
    glEnd()

def drawPlayerShip():
    global player_x, player_y, player_z, player_rot, sinking_progress, sinking_started

    glPushMatrix()
    sink_offset = sinking_progress if sinking_started else 0.0
    glTranslatef(player_x, player_y, player_z + 40 - sink_offset)

    glRotatef(player_rot, 0, 0, 1)
    
    #body of the ship
    glColor3f(0.55, 0.27, 0.07)
    glPushMatrix()
    glScalef(60, 20, 15)
    glutSolidCube(1.0)
    glPopMatrix()
    
    #deck
    glColor3f(0.75, 0.55, 0.35)
    glPushMatrix()
    glTranslatef(0, 0, 7.5)
    glScalef(55, 18, 2)
    glutSolidCube(1.0)
    glPopMatrix()
    
    #mast
    glColor3f(0.35, 0.25, 0.15)
    glPushMatrix()
    glTranslatef(0, 0, 25)
    glScalef(3, 3, 40)
    glutSolidCube(1.0)
    glPopMatrix()
    
    #sail
    glColor3f(0.95, 0.95, 0.95)
    glPushMatrix()
    glTranslatef(0, 0, 35)
    glScalef(20, 1, 25)
    glutSolidCube(1.0)
    glPopMatrix()
    
    #cannon on the left side
    glColor3f(0.3, 0.3, 0.3)
    glPushMatrix()
    glTranslatef(0, -18, 10) #ship er bam pashe
    glRotatef(90, 0, 1, 0) #bairer dike face kora
    gluCylinder(gluNewQuadric(), 5, 4, 15, 10, 10)
    glPopMatrix()
    
    #cannon on the right side
    glPushMatrix()
    glTranslatef(0, 18, 10) #ship er dan pashe
    glRotatef(90, 0, 1, 0) #bairer dike face kora
    gluCylinder(gluNewQuadric(), 5, 4, 15, 10, 10)
    glPopMatrix()
    
    #building the crow nest
    glColor3f(0.35, 0.25, 0.15)
    glPushMatrix()
    glTranslatef(0, 0, 55)
    glScalef(8, 8, 5)
    glutSolidCube(1.0)
    glPopMatrix()
    
    glPopMatrix()

def drawTreasure():
    if treasure is None:
        return

    t = glutGet(GLUT_ELAPSED_TIME) / 1000.0
    pulse = math.sin(t * 2) * 0.2 + 1.0 #sea monster er moto oscillate kore

    glPushMatrix()
    glTranslatef(treasure["x"], treasure["y"], treasure["z"])
    glColor3f(1.0, 0.84, 0.0)
    glutSolidSphere(treasure["size"] * pulse, 20, 20)
    glPopMatrix()


def drawEnemyShip(enemy):
    glPushMatrix()
    glTranslatef(enemy["x"], enemy["y"], enemy["z"] + 40)
    glRotatef(enemy["rotation"], 0, 0, 1)
    
    #body of the ship
    glColor3f(0.8, 0.2, 0.2) #enemy ship lal rong er
    glPushMatrix()
    glScalef(50, 18, 12)
    glutSolidCube(1.0)
    glPopMatrix()
    
    #deck
    glColor3f(0.9, 0.7, 0.5)
    glPushMatrix()
    glTranslatef(0, 0, 6)
    glScalef(45, 16, 2)
    glutSolidCube(1.0)
    glPopMatrix()
    
    #mast
    glColor3f(0.35, 0.25, 0.15)
    glPushMatrix()
    glTranslatef(0, 0, 20)
    glScalef(2.5, 2.5, 30)
    glutSolidCube(1.0)
    glPopMatrix()
    
    #sail
    glColor3f(0.8, 0.1, 0.1) #lal ronger sail
    glPushMatrix()
    glTranslatef(0, 0, 30)
    glScalef(15, 1, 20)
    glutSolidCube(1.0)
    glPopMatrix()
    
    #cannon
    glColor3f(0.3, 0.3, 0.3)
    glPushMatrix()
    glTranslatef(-12, 0, 8)
    glRotatef(90, 0, 1, 0)
    gluCylinder(gluNewQuadric(), 4, 3, 12, 10, 10)
    glPopMatrix()
    
    glPopMatrix()

def drawSeaMonster(monster):
    t = glutGet(GLUT_ELAPSED_TIME) / 1000.0
    pulse = math.sin(t * 2) * 0.2 + 1.0
    
    glPushMatrix()
    glTranslatef(monster["x"], monster["y"], monster["z"])
    
    #body of the sea monster
    glColor3f(0.2, 0.6, 0.3)  #green sea monster
    glutSolidSphere(monster["size"] * pulse, 20, 20)
    
    #tentacles
    glColor3f(0.1, 0.5, 0.2)
    for i in range(8):
        angle = i * 45
        rad = math.radians(angle)
        x_offset = math.cos(rad) * monster["size"] * 0.8
        y_offset = math.sin(rad) * monster["size"] * 0.8
        
        glPushMatrix()
        glTranslatef(x_offset, y_offset, 0)
        glRotatef(angle, 0, 0, 1)
        glRotatef(90, 1, 0, 0)
        gluCylinder(gluNewQuadric(), monster["size"] * 0.2, monster["size"] * 0.1, monster["size"] * 1.5, 10, 10)
        glPopMatrix()
    
    #eyes
    glColor3f(1, 1, 1)
    glPushMatrix()
    glTranslatef(monster["size"] * 0.5, 0, monster["size"] * 0.5)
    glutSolidSphere(monster["size"] * 0.2, 10, 10)
    glPopMatrix()
    
    glPushMatrix()
    glTranslatef(monster["size"] * 0.5, 0, -monster["size"] * 0.5)
    glutSolidSphere(monster["size"] * 0.2, 10, 10)
    glPopMatrix()
    
    glPopMatrix()

def morale_multiplier():
    if 0 <= player_morale <= 20:
        return 0.5
    elif 21 <= player_morale <= 40:
        return 0.75
    elif 41 <= player_morale <= 60:
        return 1.0
    elif 61 <= player_morale <= 80:
        return 1.25
    elif 81 <= player_morale <= 100:
        return 1.5
    return 1.0


def drawBullets():
    for b in bullets:
        glPushMatrix()
        glTranslatef(b["x"], b["y"], b["z"])
        glColor3f(0.7, 0.5, 0.3)
        glutSolidSphere(bullet_size / 2, 10, 10)
        glPopMatrix()
    
    for b in enemy_bullets:
        glPushMatrix()
        glTranslatef(b["x"], b["y"], b["z"])
        glColor3f(0.8, 0.2, 0.2)
        glutSolidSphere(bullet_size / 2, 10, 10)
        glPopMatrix()


def drawGameOver():
    msg = "GAME OVER - The ship has sunk. Press R to Restart"
    glColor3f(1, 0, 0)
    glWindowPos2f(100, 400)
    for c in msg:
        glutBitmapCharacter(GLUT_BITMAP_HELVETICA_18, ord(c))


def treasure_generation():
    global treasure
    if treasure is not None:
        return #only one treasure at a time

    while True:
        x = random.randint(-board_limit, board_limit)
        y = random.randint(-board_limit, board_limit)
        z = water_level + 10 #sea theke ektu upore
        dist = math.sqrt((x - player_x)**2 + (y - player_y)**2)
        if dist > treasure_min_dist:
            treasure = {"x": x, "y": y, "z": z, "size": treasure_size}
            break


def updateEnemies():
    global enemy_bullets
    current_time = time.time()
    
    for e in enemies:
        #player er dike move korbe
        dx = player_x - e["x"]
        dy = player_y - e["y"]
        dist = math.sqrt(dx**2 + dy**2)
        if dist > 0:
            dx /= dist
            dy /= dist
            e["x"] += dx * enemy_speed
            e["y"] += dy * enemy_speed
        target_angle = math.degrees(math.atan2(dy, dx))
        e["rotation"] = target_angle
        
        
        if current_time - e.get("last_shot", 0) > enemy_fire_rate:
            if dist < 300:
                e["last_shot"] = current_time

                
                dir_x = player_x - e["x"]
                dir_y = player_y - e["y"]
                dir_z = (player_z + 20) - (e["z"] + 8) #player er dike aim kora

                mag = math.sqrt(dir_x**2 + dir_y**2 + dir_z**2)
                if mag != 0:
                    dir_x /= mag
                    dir_y /= mag
                    dir_z /= mag

                
                enemy_bullets.append({
                    "x": e["x"],
                    "y": e["y"],
                    "z": e["z"] + 8,
                    "dx": dir_x,
                    "dy": dir_y,
                    "dz": dir_z
                })

def updateBullets():
    global bullets, missed_bullets, enemy_bullets, enemy_bullet_speed
    
    #player er cannon shots
    new_bullets = []
    for b in bullets:
        b["x"] += b["dx"] * bullet_speed
        b["y"] += b["dy"] * bullet_speed
        b["z"] += b["dz"] * bullet_speed

        if (-board_limit <= b["x"] <= board_limit and -board_limit <= b["y"] <= board_limit and b["z"] >= 0 and b["z"] <= board_limit):
            new_bullets.append(b)
        else:
            missed_bullets += 1
    bullets = new_bullets
    
    #enemy er cannon shot
    new_enemy_bullets = []
    for b in enemy_bullets:
        b["x"] += b["dx"] * enemy_bullet_speed
        b["y"] += b["dy"] * enemy_bullet_speed
        b["z"] += b["dz"] * enemy_bullet_speed

        if (-board_limit <= b["x"] <= board_limit and -board_limit <= b["y"] <= board_limit and b["z"] >= 0 and b["z"] <= board_limit):
            new_enemy_bullets.append(b)
    enemy_bullets = new_enemy_bullets

def updateCollisions():
    global bullets, enemies, game_score, sea_monsters, enemy_bullets, player_health, fire_rate, player_morale
    
    #player er cannon shot enemy hit korle
    new_bullets = []
    for b in bullets:
        hit = False
        for e in enemies:
            dist = math.sqrt((b["x"] - e["x"])**2 + (b["y"] - e["y"])**2 + (b["z"] - e["z"])**2)
            if dist < e["size"] + bullet_size/2:
                hit = True
                game_score += 1
                player_morale = min(max_morale, player_morale + 2)
                new_pos = spawnEnemy()
                e["x"], e["y"], e["z"] = new_pos["x"], new_pos["y"], new_pos["z"]
                break
        
        
        #player er cannon shot sea monster hit korle
        for m in sea_monsters:
            dist = math.sqrt((b["x"] - m["x"])**2 + (b["y"] - m["y"])**2 + (b["z"] - m["z"])**2)
            if dist < m["size"] + bullet_size/2:
                hit = True
                game_score += 2
                player_morale = min(max_morale, player_morale + 5)
                new_pos = spawnSeaMonster()
                m["x"], m["y"], m["z"] = new_pos["x"], new_pos["y"], new_pos["z"]

                #sea monster hit korar reward
                if player_health < max_health:
                    player_health += 1
                    print(f"Monster killed! Health restored to {player_health}.")
                break

        
        if not hit:
            new_bullets.append(b)
    bullets = new_bullets
    
    #enemy er cannon shot player k hit korle
    new_enemy_bullets = []
    for b in enemy_bullets:
        dist = math.sqrt((b["x"] - player_x)**2 + (b["y"] - player_y)**2 + (b["z"] - (player_z + 20))**2)
        if dist < 30 + bullet_size/2:
            if not invincible_mode:
                player_health -= 1
                
                player_morale = max(min_morale, player_morale - 2)
                fire_rate = max(0.1, fire_rate - 0.25) #joto health decrease korbe firing toto fast hobe
                print(f"Health: {player_health}, Fire rate: {fire_rate:.2f}s")
        else:
            new_enemy_bullets.append(b)
    enemy_bullets = new_enemy_bullets

def checkPlayerCollision():
    global player_health, player_dead, enemies, sea_monsters, fire_rate, player_morale

    if player_dead:
        return

    #enemy ship er sathe collision
    for e in enemies[:]:
        dist = math.sqrt((e["x"] - player_x)**2 + (e["y"] - player_y)**2)
        if dist < e["size"] + 40: #ship collision radius
            if invincible_mode:
                print("Invincible ram! Enemy ship destroyed.")
                enemies.remove(e) #enemy ship instantly kill hobe
                enemies.append(spawnEnemy())
            else:
                player_health -= 1
                player_morale = max(min_morale, player_morale - 2)
                fire_rate = max(0.1, fire_rate - 0.25)
                print(f"Ship collision! Health: {player_health}, Fire rate: {fire_rate:.2f}s")
                new_pos = spawnEnemy()
                e["x"], e["y"], e["z"] = new_pos["x"], new_pos["y"], new_pos["z"]

    #sea monster er sathe collision
    for m in sea_monsters[:]:
        dist = math.sqrt((m["x"] - player_x)**2 + (m["y"] - player_y)**2)
        if dist < m["size"] + 40: #monster collision radius
            if invincible_mode:
                print("Invincible ram! Sea monster destroyed.")
                sea_monsters.remove(m) #sea monster instantly kill hobe
                sea_monsters.append(spawnSeaMonster())
            else:
                player_health -= 1
                player_morale = max(min_morale, player_morale - 2)
                fire_rate = max(0.1, fire_rate - 0.25)
                print(f"Monster collision! Health: {player_health}, Fire rate: {fire_rate:.2f}s")
                new_pos = spawnSeaMonster()
                m["x"], m["y"], m["z"] = new_pos["x"], new_pos["y"], new_pos["z"]

def checkTreasureCollision():
    global treasure, game_score, player_health, player_morale

    if treasure is None:
        return

    dist = math.sqrt((player_x - treasure["x"])**2 + (player_y - treasure["y"])**2)
    if dist < 40: #treasure collection er radius
        print("Treasure collected!")
        game_score += 3 #treasure collection er reward
        player_morale = min(max_morale, player_morale + 3)
        if player_health < max_health:
            player_health += 1
            print(f"Health restored to {player_health}")
        treasure = None #remove treasure



def updateCheatMode_shootcheat():
    global player_rot, bullets, last_fire_time, fire_rate
    if not cheat_mode or player_dead:
        return
    
    effective_fire_rate = fire_rate / morale_multiplier()
    player_rot = (player_rot + 0.5) % 360

    now = time.time()
    if now - last_fire_time < effective_fire_rate:
        return


    e = closest_enemy_to_player()
    if e is None:
        return

    
    dx = e["x"] - player_x
    dy = e["y"] - player_y
    dz = (e["z"] + 20) - (player_z + 8) #enemy ship er center e aim kora
    mag = math.sqrt(dx**2 + dy**2 + dz**2)
    if mag == 0:
        return
    dx /= mag
    dy /= mag
    dz /= mag

    #ship er samne theke cannon shot spawn hocche
    spawn_x = player_x + math.cos(math.radians(player_rot)) * 30
    spawn_y = player_y + math.sin(math.radians(player_rot)) * 30
    spawn_z = player_z + 8

    bullets.append({
        "x": spawn_x,
        "y": spawn_y,
        "z": spawn_z,
        "dx": dx,
        "dy": dy,
        "dz": dz
    })
    
    last_fire_time = now
    print("Cheat shot aimed at enemy!")


def drawText(x, y, text):
    glWindowPos2f(x, y)
    for ch in text:
        glutBitmapCharacter(GLUT_BITMAP_HELVETICA_18, ord(ch))

def drawHUD():
    global game_score, player_health, missed_bullets, fire_rate
    glColor3f(1, 1, 1)
    drawText(10, 780, f"Score: {game_score}")
    drawText(10, 760, f"Health: {player_health}")
    drawText(10, 740, f"Missed: {missed_bullets}")
    drawText(10, 720, f"Fire Rate: {fire_rate:.2f}s")
    drawText(10, 700, f"Morale: {player_morale}")


def spawnEnemy():
    while True:
        x = random.randint(-board_limit, board_limit)
        y = random.randint(-board_limit, board_limit)
        z = water_level
        dist = math.sqrt((x - player_x)**2 + (y - player_y)**2)
        if dist > enemy_min_dist:
            return {"x": x, "y": y, "z": z, "size": 25, "rotation": 0}

def spawnSeaMonster():
    while True:
        x = random.randint(-board_limit, board_limit)
        y = random.randint(-board_limit, board_limit)
        z = water_level
        dist = math.sqrt((x - player_x)**2 + (y - player_y)**2)
        if dist > monster_min_dist:
            return {"x": x, "y": y, "z": z, "size": 30}

def initEnemies():
    global enemies
    enemies = []
    for i in range(enemy_count):
        enemies.append(spawnEnemy())

def initSeaMonsters():
    global sea_monsters
    sea_monsters = []
    for i in range(monster_count):
        sea_monsters.append(spawnSeaMonster())

def restartGame():
    global player_x, player_y, player_z, player_rot, player_dead
    global player_health, missed_bullets, game_score, fire_rate
    global enemies, bullets, enemy_bullets, cheat_mode, auto_camera, last_fire_time
    global sinking_progress, sinking_started
    sinking_progress = 0.0
    sinking_started = False

    #reset game
    player_x, player_y, player_z = 0.0, 0.0, water_level
    player_rot = 0.0
    player_dead = False
    player_health = max_health
    fire_rate = 1.0 #fire rate will also be reset

    
    missed_bullets = 0
    game_score = 0

    
    bullets = []
    enemy_bullets = []
    cheat_mode = False
    auto_camera = False
    last_fire_time = 0.0

    
    initEnemies()
    initSeaMonsters()

def specialKeyListener(key, x, y):
    global camera_angle, camera_height
    if key == GLUT_KEY_LEFT:
        camera_angle -= 3
    if key == GLUT_KEY_RIGHT:
        camera_angle += 3
    if key == GLUT_KEY_UP:
        camera_height += 3
    if key == GLUT_KEY_DOWN:
        camera_height -= 3

def keyboardListener(key, x, y):
    global player_x, player_y, player_rot, cheat_mode, auto_camera
    global player_dead, last_fire_time, fire_rate
    step = 10.0 * morale_multiplier()
    rot_step = 5.0

    if key == b'r':
        restartGame()
        return

    if player_dead:
        return

    half_width = BOARD_WIDTH/2
    half_height = BOARD_HEIGHT/2
    player_half_size = 30

    rad = math.radians(player_rot)
    if key == b'w':
        player_x += step*math.cos(rad)
        player_y += step*math.sin(rad)
    elif key == b's':
        player_x -= step*math.cos(rad)
        player_y -= step*math.sin(rad)
    elif key == b'a':
        player_rot += rot_step
    elif key == b'd':
        player_rot -= rot_step
    elif key == b'c':
        cheat_mode = not cheat_mode
    elif key == b'v':
        auto_camera = not auto_camera
    elif key == b'i' or key == b'I':
        global invincible_mode
        invincible_mode = not invincible_mode
        print(f"Invincibility Mode: {invincible_mode}")


    player_x = max(-half_width+player_half_size, min(player_x, half_width-player_half_size))
    player_y = max(-half_height+player_half_size, min(player_y, half_height-player_half_size))

def mouseListener(button, state, x, y):
    global camera_mode, bullets, player_dead, last_fire_time, fire_rate

    effective_fire_rate = fire_rate / morale_multiplier()
    if button == GLUT_RIGHT_BUTTON and state == GLUT_DOWN:
        camera_mode = 1 - camera_mode

    if player_dead:
        return
    
    if button == GLUT_LEFT_BUTTON and state == GLUT_DOWN:
        now = time.time()
        if now - last_fire_time < effective_fire_rate:
            return
            
        rad = math.radians(player_rot)

        #ship er samne theke cannon shots spawn hobe
        spawn_x = player_x + math.cos(rad) * 30
        spawn_y = player_y + math.sin(rad) * 30
        spawn_z = player_z + 8

        bullets.append({
            "x": spawn_x,
            "y": spawn_y,
            "z": spawn_z,
            "dx": math.cos(rad),
            "dy": math.sin(rad),
            "dz": 0
        })
        
        last_fire_time = now
        print("Cannon fired forward!")


def showScreen():
    global player_dead, player_health, missed_bullets, sinking_started, sinking_progress
    glClear(GL_COLOR_BUFFER_BIT | GL_DEPTH_BUFFER_BIT)
    glEnable(GL_DEPTH_TEST)
    glLoadIdentity()
    glViewport(0,0,1000,800)

    setupCamera()
    drawWater()
    drawPlayerShip()
    

    if not player_dead:
        updateCheatMode_shootcheat()
        updateBullets()
        updateCollisions()
        updateEnemies()
        checkPlayerCollision()
        checkTreasureCollision()
        treasure_generation()
        drawTreasure()

        if player_health <= 0 and not sinking_started:
            player_dead = True
            sinking_started = True
    else:
    #health 0 hole ship sink korbe
        global sinking_progress
        if sinking_progress < 200: #panir depth
            sinking_progress += 0.5 #shiper sink er speed

    if len(enemies) < enemy_count:
        enemies.append(spawnEnemy())
    
    if len(sea_monsters) < monster_count:
        sea_monsters.append(spawnSeaMonster())

    # Draw enemies
    for e in enemies:
        drawEnemyShip(e)
    
    # Draw sea monsters
    for m in sea_monsters:
        drawSeaMonster(m)
    
    drawBullets()
    

    if player_dead:
        drawGameOver()
    
   
    glMatrixMode(GL_PROJECTION)
    glPushMatrix()
    glLoadIdentity()
    gluOrtho2D(0, 1000, 0, 800)
    glMatrixMode(GL_MODELVIEW)
    glPushMatrix()
    glLoadIdentity()
    
    drawHUD()
    
    glPopMatrix()
    glMatrixMode(GL_PROJECTION)
    glPopMatrix()
    glMatrixMode(GL_MODELVIEW)

    glutSwapBuffers()

def main():
    glutInit()
    glutInitDisplayMode(GLUT_DOUBLE | GLUT_RGB | GLUT_DEPTH)
    glutInitWindowSize(1000,800)
    glutInitWindowPosition(0,0)
    glutCreateWindow(b"Pirate Ship Battle")

    glutDisplayFunc(showScreen)
    glutKeyboardFunc(keyboardListener)
    glutSpecialFunc(specialKeyListener)
    glutMouseFunc(mouseListener)
    glutIdleFunc(idle)

    initEnemies()
    initSeaMonsters()
    glEnable(GL_DEPTH_TEST)
    glutMainLoop()

if __name__ == "__main__":
    main()