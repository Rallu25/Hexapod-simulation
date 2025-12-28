from vpython import *
import numpy as np

# Set window size and position
scene.width = 1000
scene.height = 800
scene.title = "Hexapod Simulation"
scene.align = 'none'

# Camera setting (top view, slightly tilted)
scene.camera.pos = vector(0, 15, 10)
scene.camera.axis = vector(0, -15, -10)

# create room with predifined textures
room_floor = box(pos=vector(0, 0, 0), size=vector(20, 0.2, 20), texture=textures.stucco)
room_walls = [
    box(pos=vector(0, 5, -10), size=vector(20, 10, 0.1), texture=textures.wood),
    box(pos=vector(0, 5, 10), size=vector(20, 10, 0.1), texture=textures.wood),
    box(pos=vector(-10, 5, 0), size=vector(0.1, 10, 20), texture=textures.wood),
    box(pos=vector(10, 5, 0), size=vector(0.1, 10, 20), texture=textures.wood),
    box(pos=vector(0, 10, 0), size=vector(20, 0.1, 20), texture=textures.stucco)
]

# hexapod body
robot_body = sphere(pos=vector(0, 0.5, 0), radius=0.5, color=color.black)

# hedapod legs
legs = []
cones = []
leg_length = 1.0
angles = [i * pi / 4 for i in range(8)]

for angle in angles:
    start_pos = vector(cos(angle) * 0.5, 0.3, sin(angle) * 0.5)
    direction = vector(cos(angle), 0, sin(angle)).norm() * leg_length

    leg = cylinder(pos=robot_body.pos + start_pos, axis=direction, radius=0.05, color=color.black)
    legs.append(leg)

    cone_tip = leg.pos + leg.axis
    cone_obj = cone(pos=cone_tip, axis=direction.norm() * 0.3, radius=0.1, color=color.black)
    cones.append(cone_obj)

# the eyes
eye_left = sphere(pos=robot_body.pos + vector(0.2, 0.3, 0.4), radius=0.1, color=color.white)
eye_right = sphere(pos=robot_body.pos + vector(-0.2, 0.3, 0.4), radius=0.1, color=color.white)

# Pupils
pupil_left = sphere(pos=eye_left.pos + vector(0, 0, 0.05), radius=0.08, color=color.blue)
pupil_right = sphere(pos=eye_right.pos + vector(0, 0, 0.05), radius=0.08, color=color.blue)

# global variables
movement_direction = vector(0, 0, 0)
room_size = 10
obstacles = [
    sphere(pos=vector(3, 0.5, 3), radius=0.5, color=color.red),
    box(pos=vector(-3, 0.5, -3), size=vector(1, 1, 1), color=color.green),
    cylinder(pos=vector(2, 0, -2), axis=vector(0, 1, 0), radius=0.5, color=color.yellow)
]
web_projectile = None

# animation of the legs
def animate_legs(t):
    for i, angle in enumerate(angles):
        offset = np.sin(t + i * pi / 4) * 0.2
        start_pos = vector(cos(angle) * 0.5, 0.3 + offset, sin(angle) * 0.5)
        direction = vector(cos(angle), 0, sin(angle)).norm() * leg_length

        legs[i].pos = robot_body.pos + start_pos
        legs[i].axis = direction

        cones[i].pos = legs[i].pos + legs[i].axis
        cones[i].axis = direction.norm() * 0.3

# collision with walls
def check_wall_collisions(direction):
    future_pos = robot_body.pos + direction
    if abs(future_pos.x) > room_size - robot_body.radius or abs(future_pos.z) > room_size - robot_body.radius:
        return True
    return False

# collision with the objects
def check_obstacle_collisions():
    for obstacle in obstacles:
        if mag(robot_body.pos - obstacle.pos) < robot_body.radius + 0.5:
            obstacle.color = color.cyan  # change the color of an object
            return True
    return False

# jump function
def spider_jump():
    for _ in range(10):
        rate(30)
        robot_body.pos.y += 0.1
        for leg in legs:
            leg.pos.y += 0.1
        eye_left.pos.y += 0.1
        eye_right.pos.y += 0.1
        pupil_left.pos.y += 0.1
        pupil_right.pos.y += 0.1
    for _ in range(10):
        rate(30)
        robot_body.pos.y -= 0.1
        for leg in legs:
            leg.pos.y -= 0.1
        eye_left.pos.y -= 0.1
        eye_right.pos.y -= 0.1
        pupil_left.pos.y -= 0.1
        pupil_right.pos.y -= 0.1

# throw canvas
def throw_web():
    global web_projectile
    if web_projectile is None:
        web_projectile = sphere(pos=robot_body.pos, radius=0.1, color=color.white, make_trail=True)

# animation
def animate_web():
    global web_projectile, obstacles
    if web_projectile:
        web_projectile.pos.z += 0.2  # Mișcă pânza înainte
        for obstacle in obstacles:
            if mag(web_projectile.pos - obstacle.pos) < 0.5:  # Coliziune cu obstacol
                obstacle.visible = False
                obstacles.remove(obstacle)
                web_projectile.visible = False
                web_projectile = None
                break

# Function for movement
def move_robot(evt):
    key = evt.key

    if key == ' ':
        throw_web()
        return

    step = vector(0, 0, 0)
    if key == 'up':
        step = vector(0, 0, 0.2)
    elif key == 'down':
        step = vector(0, 0, -0.2)
    elif key == 'left':
        step = vector(-0.2, 0, 0)
    elif key == 'right':
        step = vector(0.2, 0, 0)

    if check_wall_collisions(step):
        spider_jump()
    elif check_obstacle_collisions():
        spider_jump()
    else:
        robot_body.pos += step
        eye_left.pos += step
        eye_right.pos += step
        pupil_left.pos += step
        pupil_right.pos += step


scene.bind('keydown', move_robot)

# Bucla principală
t = 0
while True:
    rate(60)
    t += 0.1
    animate_legs(t)
    animate_web()
