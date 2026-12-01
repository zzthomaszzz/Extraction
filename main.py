import sys

import pygame.mouse

from client import Client
from mapSystem import MapSystem
from player import *
from projectile import *

host = "127.0.0.1"
port = 5000

try:
    client = Client(host, port)
except ConnectionRefusedError:
    print("Server is not in_game or in_lobby is full")
    sys.exit()

def isEnemy(_id):
    if team_choice == 1:
        if _id in team_2:
            return True
    if team_choice == 2:
        if _id in team_1:
            return True
    return False

def getEnemyTeam():
    if team_choice == 1:
        return team_2
    elif team_choice == 2:
        return team_1

def getAllyTeam():
    if team_choice == 1:
        return team_1
    elif team_choice == 2:
        return team_2

def get_projectiles(_packet):
    data = []
    for key, value in _packet.items():
        if key != "team 1" and key != "team 2":
            for _proj in value["proj"]:
                data.append(_proj)
    return data

def get_hp_percent():
    return player.health / player.max_health

def get_character_image(name, state=1):
    match name:
        case "mage":
            _image = mage
        case "soldier":
            if state == 1:
                _image = soldier
            elif state == 2:
                _image = soldier_boost
        case "alien":
            if state == 1:
                _image = alien
            elif state == 2:
                _image = alien_rage
        case "medic sniper":
            if state == 1:
                _image = medic_sniper
            elif state == 2:
                _image = medic_sniper_offensive
        case _:
            _image = default_player
    return _image

def to_color(number):
    match number:
        case 1:
            _color = (255, 0, 0)
        case 2:
            _color = (0, 255, 0)
        case 3:
            _color = (0, 0, 255)
        case 4:
            _color = (255, 255, 255)
        case 5:
            _color = (0, 255, 255)
        case 6:
            _color = (255, 255, 0)
        case _:
            _color = (0, 0, 0)
    return _color

def use_primary():
    match character_choice:
        case "soldier":
            player.primary(pygame.mouse.get_pos())
        case "mage":
            player.primary(pygame.mouse.get_pos())
        case "alien":
            player.primary()
        case "medic sniper":
            player.primary(pygame.mouse.get_pos())
        case _:
            pass

def use_secondary():
    match character_choice:
        case "soldier":
            player.secondary()
        case "mage":
            player.secondary(map_system.getNodeFromPos(pygame.mouse.get_pos()[0], pygame.mouse.get_pos()[1]))
        case "alien":
            player.secondary()
        case "medic sniper":
            player.secondary()
        case _:
            pass

#-----------------------------------------------------------------------------------------------------------------------
#PRE-LOBBY
pygame.init()
#make sure the screen size is divisible by 32

#ASSETS
game_map = pygame.image.load("asset/map.png")
lobby = pygame.image.load("asset/lobby.png")
soldier = pygame.image.load("asset/soldier.png")
soldier_boost = pygame.image.load("asset/soldier_boostt.png")
alien = pygame.image.load("asset/alien.png")
alien_rage = pygame.image.load("asset/alien_rage.png")
mage = pygame.image.load("asset/mage.png")
medic_sniper = pygame.image.load("asset/medic_sniper.png")
medic_sniper_offensive = pygame.image.load("asset/medic_sniper_offense.png")
default_player = pygame.image.load("asset/default_player.png")
bullet = pygame.image.load("asset/bullet.png")
slow_phase_1 = pygame.image.load("asset/slow_1.png")
slow_phase_2 = pygame.image.load("asset/slow_2.png")
claw = pygame.image.load("asset/claw.png")
med_bullet = pygame.image.load("asset/med_bullet.png")

team_holder = [
    [pygame.rect.Rect(160, 608, 192, 64), 1],
    [pygame.rect.Rect(928, 608, 192, 64), 2],
]

character_holder = [
    [pygame.rect.Rect(608, 480, 64, 64), "soldier"],
    [pygame.rect.Rect(736, 480, 64, 64), "mage"],
    [pygame.rect.Rect(480, 480, 64, 64), "alien"],
    [pygame.rect.Rect(352, 480, 64, 64), "medic sniper"]
]

ready_holder = pygame.rect.Rect(480, 672, 320, 64)
color_holder = pygame.rect.Rect(576, 384, 128, 8)

###
team_1_holder = [
    pygame.rect.Rect(64, 64, 64, 64),
    pygame.rect.Rect(64, 192, 64, 64),
    pygame.rect.Rect(64, 320, 64, 64)
]

team_1_ready_holder = [
    pygame.rect.Rect(160, 96, 32, 32),
    pygame.rect.Rect(160, 224, 32, 32),
    pygame.rect.Rect(160, 352, 32, 32)
]

###
team_2_holder = [
    pygame.rect.Rect(1152, 64, 64, 64),
    pygame.rect.Rect(1152, 192, 64, 64),
    pygame.rect.Rect(1152, 320, 64, 64)
]

team_2_ready_holder = [
    pygame.rect.Rect(1088, 96, 32, 32),
    pygame.rect.Rect(1088, 224, 32, 32),
    pygame.rect.Rect(1088, 352, 32, 32)
]

client_id = client.get(["initialize"])

if client_id is None:
    print("Failed to receive initial id")
    sys.exit()

client_color = to_color(client_id)

screen = pygame.display.set_mode((1280, 800))
clock = pygame.time.Clock()
in_lobby = True

character_choice = None
team_choice = None
ready_status = False
team_1 = []
team_2 = []
characters = {}
players_tick = {
    1: 0,
    2: 0,
    3: 0,
    4: 0,
    5: 0,
    6: 0
}
#-----------------------------------------------------------------------------------------------------------------------
# LOBBY
while in_lobby:

    packet = {
        "team": team_choice,
        "character": character_choice,
        "ready": ready_status,
    }

    lobby_data = client.get(["lobby", packet])

    team_1 = lobby_data["team 1"]
    team_2 = lobby_data["team 2"]
    characters = lobby_data["characters"]
    ready = lobby_data["ready"]

    if lobby_data["start"]:
        in_lobby = False

    if client_id in team_1:
        team_choice = 1
    elif client_id in team_2:
        team_choice = 2
    if client_id in characters:
        character_choice = characters[client_id]

    clock.tick(30)

    for event in pygame.event.get():
        if event.type == pygame.QUIT:
            pygame.quit()
            sys.exit()
        if event.type == pygame.MOUSEBUTTONDOWN:
            if event.button == 1:
                if client_id in ready:
                    if not ready[client_id]:
                        for spawning_zone in team_holder:
                            if spawning_zone[0].collidepoint(pygame.mouse.get_pos()):
                                team_choice = spawning_zone[1]
                        for character in character_holder:
                            if character[0].collidepoint(pygame.mouse.get_pos()):
                                character_choice = character[1]
                        if ready_holder.collidepoint(pygame.mouse.get_pos()):
                            if character_choice is not None and team_choice is not None:
                                ready_status = True


    screen.blit(lobby, (0, 0))

    if character_choice is not None:
        image = get_character_image(character_choice)
        new_width = image.get_width() * 4
        new_height = image.get_height() * 4
        new_size = (new_width, new_height)
        scaled_image = pygame.transform.scale(image, new_size)
        screen.blit(scaled_image, (color_holder.x, color_holder.y - 128))

    pygame.draw.rect(screen, client_color, color_holder)

    count = 0
    for player in team_1:
        color = to_color(player)
        pygame.draw.rect(screen, color, team_1_holder[count], 5)

        if player in characters:
            character = characters[player]
            image = get_character_image(character)
            new_width = image.get_width() * 2
            new_height = image.get_height() * 2
            new_size = (new_width, new_height)
            scaled_image = pygame.transform.scale(image, new_size)
            screen.blit(scaled_image, (team_1_holder[count].x, team_1_holder[count].y))

        if player in ready:
            if ready[player]:
                pygame.draw.rect(screen, "green", team_1_ready_holder[count])
        count += 1

    count = 0
    for player in team_2:
        color = to_color(player)
        pygame.draw.rect(screen, color, team_2_holder[count], 5)

        if player in characters:
            character = characters[player]
            image = get_character_image(character)
            new_width = image.get_width() * 2
            new_height = image.get_height() * 2
            new_size = (new_width, new_height)
            scaled_image = pygame.transform.scale(image, new_size)
            screen.blit(scaled_image, (team_2_holder[count].x, team_2_holder[count].y))

        if player in ready:
            if ready[player]:
                pygame.draw.rect(screen, "green", team_2_ready_holder[count])
        count += 1

    for holder in team_holder:
        if holder[1] == team_choice:
            pygame.draw.rect(screen, "green", holder[0], 2)
        else:
            pygame.draw.rect(screen, "blue", holder[0], 2)

    for holder in character_holder:
        if holder[1] == character_choice:
            pygame.draw.rect(screen, "green", holder[0], 2)
        else:
            pygame.draw.rect(screen, "blue", holder[0], 2)
        image = get_character_image(holder[1])
        new_width = image.get_width() * 2
        new_height = image.get_height() * 2
        new_size = (new_width, new_height)
        scaled_image = pygame.transform.scale(image, new_size)
        screen.blit(scaled_image, (holder[0].x, holder[0].y))

    pygame.display.flip()

#-----------------------------------------------------------------------------------------------------------------------
#PRE-GAME
del ready_holder
del color_holder
del team_1_holder
del team_1_ready_holder
del team_2_holder
del team_2_ready_holder

capture_zone = pygame.rect.Rect(512, 320, 255, 127)

obstacles = [
    pygame.rect.Rect(224, 288, 63, 63),
    pygame.rect.Rect(128, 352, 63, 63),
    pygame.rect.Rect(256, 704, 31, 31),
    pygame.rect.Rect(256, 576, 63, 63),
    pygame.rect.Rect(896, 0, 31, 63),
    pygame.rect.Rect(352, 192, 63, 63),
    pygame.rect.Rect(512, 160, 95, 63),
    pygame.rect.Rect(32, 256, 127, 31),
    pygame.rect.Rect(32, 288, 31, 63),
    pygame.rect.Rect(256, 448, 31, 127),
    pygame.rect.Rect(288, 96, 63, 63),
    pygame.rect.Rect(384, 320, 31, 63),
    pygame.rect.Rect(288, 640, 127, 31),
    pygame.rect.Rect(384, 544, 63, 31),
    pygame.rect.Rect(320, 736, 95, 63),
    pygame.rect.Rect(480, 256, 63, 63),
    pygame.rect.Rect(512, 384, 31, 31),
    pygame.rect.Rect(576, 320, 63, 31),
    pygame.rect.Rect(512, 480, 63, 63),
    pygame.rect.Rect(480, 672, 127, 31),
    pygame.rect.Rect(512, 704, 31, 31),
    pygame.rect.Rect(608, 608, 127, 31),
    pygame.rect.Rect(672, 480, 31, 31),
    pygame.rect.Rect(768, 512, 127, 95),
    pygame.rect.Rect(928, 576, 63, 63),
    pygame.rect.Rect(1152, 448, 31, 63),
    pygame.rect.Rect(832, 416, 31, 63),
    pygame.rect.Rect(1024, 416, 63, 31),
    pygame.rect.Rect(896, 320, 95, 63),
    pygame.rect.Rect(1024, 352, 31, 63),
    pygame.rect.Rect(704, 352, 31, 63),
    pygame.rect.Rect(832, 288, 31, 31),
    pygame.rect.Rect(768, 192, 31, 31),
    pygame.rect.Rect(1024, 224, 63, 63),
    pygame.rect.Rect(608, 64, 95, 63),
    pygame.rect.Rect(768, 64, 95, 63),
    pygame.rect.Rect(1024, 96, 63, 63),
]

heal_zone = [
    pygame.rect.Rect(64, 288, 31, 31),
    pygame.rect.Rect(608, 736, 31, 31),
    pygame.rect.Rect(1056, 384, 31, 31),
    pygame.rect.Rect(576, 32, 31, 31),
]

spawn_zone = [
    pygame.rect.Rect(0, 0, 96, 96),
    pygame.rect.Rect(1184, 704, 96, 96),
]

if team_choice is None or character_choice is None:
    print("Couldn't create player object")
    pygame.quit()
    sys.exit()

match character_choice:
    case "mage":
        player = Mage(client_id, [spawn_zone[team_choice - 1].centerx, spawn_zone[team_choice - 1].centery])
    case "soldier":
        player = Soldier(client_id, [spawn_zone[team_choice - 1].centerx, spawn_zone[team_choice - 1].centery])
    case "alien":
        player = Alien(client_id, [spawn_zone[team_choice - 1].centerx, spawn_zone[team_choice - 1].centery])
    case "medic sniper":
        player = MedicSniper(client_id, [spawn_zone[team_choice - 1].centerx, spawn_zone[team_choice - 1].centery])
    case _:
        player = Player(client_id, [spawn_zone[team_choice - 1].centerx, spawn_zone[team_choice - 1].centery])

damage_dealt = []
slow_applied = []
heal_applied = []

map_system = MapSystem(1280, 800, obstacles, spawn_zone)

def handle_player(_player, mod):
    _player.rect.x += (_player.right - _player.left) * (_player.speed * mod)* dt
    _player.rect.x = max(_player.rect.x, 0)
    if _player.rect.x + 32 > 1280:
        _player.rect.x = 1280 - 32
    adjust_horizontal(_player, map_system.obstacles)

    _player.rect.y += (_player.down - _player.up) * (_player.speed * mod) * dt
    _player.rect.y = max(_player.rect.y, 0)
    if _player.rect.y + 32 > 800:
        _player.rect.y = 800 - 32
    adjust_vertical(_player, map_system.obstacles)


def adjust_horizontal(_player, _obstacle_list):
    for rect in _obstacle_list:
        if _player.rect.colliderect(rect):
            if rect.left < _player.rect.right < rect.right:
                _player.rect.right = rect.left
                break
            elif rect.left < _player.rect.left < rect.right:
                _player.rect.left = rect.right
                break


def adjust_vertical(_player, _obstacle_list):
    for rect in _obstacle_list:
        if _player.rect.colliderect(rect):
            if rect.top < _player.rect.top < rect.bottom:
                _player.rect.top = rect.bottom
                break
            elif rect.top < _player.rect.bottom < rect.bottom:
                _player.rect.bottom = rect.top
                break
#Global Data
#Where the server data will come through

current_players = client.get(["all active player", player.id])
enemyTeam = getEnemyTeam()
allyTeam = getAllyTeam()

point = 0

winner = ""
in_winner_screen = True

dead_timer = 5
dead_counter = 0.0

team_1_point = 0.0
team_2_point = 0.0

win_condition = 100

heal_zone_heal_per_second = 100
point_per_second = 1

grid_show = False

in_game = True
dt = 0
client_tick = 0

#-----------------------------------------------------------------------------------------------------------------------
#GAME

def get_heal_received(_packet):
    total_heal = 0
    for key, value in _packet.items():
        if key != "team 1" and key != "team 2":
            heal = value["heal"]
            for instance in heal:
                if instance[0] == client_id and players_tick[key] != value["tick"]:
                    total_heal += instance[1]
    return total_heal

def get_damage_received(_packet):
    total_damage = 0
    for key, value in _packet.items():
        if key != "team 1" and key != "team 2":
            damage_received = value["dmg"]
            for instance in damage_received:
                if instance[0] == client_id and players_tick[key] != value["tick"]:
                    total_damage += instance[1]
    return total_damage

def get_slow_received(_packet):
    total_slow = 1
    for key, value in _packet.items():
        if key != "team 1" and key != "team 2":
            slow_received = value["slow"]
            for instance in slow_received:
                if instance[0] == client_id:
                    total_slow *= instance[1]
    return total_slow

def update_tick(_packet):
    for key, value in _packet.items():
        if key != "team 1" and key != "team 2":
            tick_value = value["tick"]
            if tick_value != players_tick[key]:
                players_tick[key] = tick_value

def get_positions(_packet):
    _data = {}
    for key, value in _packet.items():
        if key != "team 1" and key != "team 2":
            coordinate = {"x": value["x"], "y": value["y"]}
            _data[key] = coordinate
    return _data

def update_team_points(_packet):
    global team_1_point
    global team_2_point
    for key, value in _packet.items():
        if key == "team 1":
            team_1_point = value
        if key == "team 2":
            team_2_point = value

def draw_bullet(string):
    _, _x, _y = string.split()
    _x, _y = float(_x), float(_y)
    screen.blit(bullet, (_x, _y))

def draw_claw(string):
    _, _x, _y = string.split()
    _x, _y = float(_x), float(_y)
    screen.blit(claw, (_x, _y))

def draw_fire_zone(string):
    _, _x, _y, _phase = string.split()
    _x, _y, _phase = float(_x), float(_y), int(_phase)
    if _phase == 1:
        screen.blit(slow_phase_1, (_x, _y))
    elif _phase == 2:
        screen.blit(slow_phase_2, (_x, _y))

def draw_medic_bullet(string):
    _, _x, _y = string.split()
    _x, _y = float(_x), float(_y)
    screen.blit(med_bullet, (_x, _y))

def draw_progress_bar():
    team_1_progress_bar = pygame.rect.Rect(96, 0, 320, 32)
    team_2_progress_bar = pygame.rect.Rect(864, 768, 320, 32)
    team_1_progress = pygame.rect.Rect(96, 0, (team_1_point / win_condition) * 320, 32)
    team_2_progress = pygame.rect.Rect(864, 768, (team_2_point / win_condition) * 320, 32)

    pygame.draw.rect(screen, "blue", team_1_progress_bar, 2)
    pygame.draw.rect(screen, "orange", team_1_progress)
    pygame.draw.rect(screen, "blue", team_2_progress_bar, 2)
    pygame.draw.rect(screen, "orange", team_2_progress)

while in_game:

    if player.isDead:
        if dead_counter > dead_timer:
            player.respawn()
            dead_counter = 0.0
        else:
            dead_counter += dt

    packet = {
        "tick": client_tick,
        "x": player.rect.x,
        "y": player.rect.y,
        "hp": get_hp_percent(),
        "proj": player.get_projectile(),
        "state": player.state,
        "dmg": damage_dealt,
        "slow": slow_applied,
        "heal": heal_applied,
        "point": point
    }

    server_packet = client.get(["packet", packet])
    point = 0.0
    server_projectile = get_projectiles(server_packet)

    speed_mod = get_slow_received(server_packet)
    dmg_received = get_damage_received(server_packet)
    heal_received = get_heal_received(server_packet)

    player_pos = get_positions(server_packet)
    slow_applied = player.get_slow_applied(enemyTeam, allyTeam, player_pos)
    damage_dealt = player.get_damage_dealt(enemyTeam, player_pos)
    heal_applied = player.get_heal_applied(allyTeam, player_pos)

    player.update(dt)

    player.update_projectile(dt, obstacles)

    update_team_points(server_packet)

    player.heal(heal_received)

    player.take_damage(dmg_received)

    handle_player(player, speed_mod)

    if player.rect.colliderect(capture_zone):
        point += dt * point_per_second

    if player.rect.collidelist(heal_zone) != -1:
        player.heal(heal_zone_heal_per_second*dt)

    map_system.handle_fog(map_system.getEntityNode(player), player.vision)

    if player.health <= 0 and not player.isDead:
        player.death()
        point -= 10
        if player.id in team_1:
            player.rect.center = spawn_zone[0].center
        elif player.id in team_2:
            player.rect.center = spawn_zone[1].center
        dead_counter = 0.0

    for event in pygame.event.get():
        if event.type == pygame.QUIT:
            in_game = False
            in_winner_screen = False
        if event.type == pygame.MOUSEBUTTONDOWN:
            if event.button == 1:
                use_primary()
            if event.button == 3:
                use_secondary()
        if event.type == pygame.KEYDOWN:
            if event.key == pygame.K_a:
                player.left = 1
            if event.key == pygame.K_d:
                player.right = 1
            if event.key == pygame.K_s:
                player.down = 1
            if event.key == pygame.K_w:
                player.up = 1
            if event.key == pygame.K_ESCAPE:
                pygame.quit()
                sys.exit()
            if event.key == pygame.K_k:
                grid_show = True
        if event.type == pygame.KEYUP:
            if event.key == pygame.K_a:
                player.left = 0
            if event.key == pygame.K_d:
                player.right = 0
            if event.key == pygame.K_s:
                player.down = 0
            if event.key == pygame.K_w:
                player.up = 0
            if event.key == pygame.K_k:
                grid_show = False


##########################################################
    #DRAWING
    screen.blit(game_map, (0, 0))

    for entity in current_players:
        if entity is not client_id:
            if entity in server_packet:
                for proj in server_packet[entity]["proj"]:
                    _id = int(proj[0])
                    match _id:
                        case 2:
                            draw_bullet(proj)
                        case 3:
                            draw_fire_zone(proj)
                        case 4:
                            draw_claw(proj)
                        case 5:
                            draw_medic_bullet(proj)
                        case _:
                            pass


    for proj in player.get_projectile():
        _id = int(proj[0])
        match _id:
            case 2:
                draw_bullet(proj)
            case 3:
                draw_fire_zone(proj)
            case 4:
                draw_claw(proj)
            case 5:
                draw_medic_bullet(proj)
            case _:
                pass


    for entity in current_players:
        if entity is not client_id:
            if entity in characters and entity in server_packet:
                image = get_character_image(characters[entity], server_packet[entity]["state"])
                x = server_packet[entity]["x"]
                y = server_packet[entity]["y"]
                screen.blit(image, (x,y))
                current_hp = server_packet[entity]["hp"] * 32
                current_hp_rect = pygame.rect.Rect(server_packet[entity]["x"], server_packet[entity]["y"] - 10, current_hp, 5)
                pygame.draw.rect(screen, to_color(entity), current_hp_rect)
                if isEnemy(entity):
                    pygame.draw.rect(screen, "red", current_hp_rect)
                else:
                    pygame.draw.rect(screen, "green", current_hp_rect)

    player_image = get_character_image(character_choice, player.state)
    screen.blit(player_image, (player.rect.x, player.rect.y))
    current_hp = get_hp_percent() * 32
    current_hp_rect = pygame.rect.Rect(player.rect.x, player.rect.y - 10, current_hp, 5)
    pygame.draw.rect(screen, to_color(client_color), current_hp_rect)
    pygame.draw.rect(screen, "green", current_hp_rect)
    #Drawing fog of war
    map_system.draw()

    if grid_show:
        for node in map_system.nodes:
            for i in node:
                pygame.draw.rect(pygame.display.get_surface(), "red", i.rect, 1)

    draw_progress_bar()

    if team_1_point >= 100 or team_2_point >= 100:
        if team_1_point > team_2_point:
            winner = "Team 1"
        else:
            winner = "Team 2"
        in_game = False

    # flip() the display to put your work on screen
    pygame.display.flip()
    update_tick(server_packet)

    dt = clock.tick(30) / 1000
    client_tick += 1

win_image = None
if winner == "Team 1":
    win_image = pygame.image.load("asset/team_1.png")
else:
    win_image = pygame.image.load("asset/team_2.png")

while in_winner_screen:

    for event in pygame.event.get():
        if event.type == pygame.QUIT:
            in_winner_screen = False
        if event.type == pygame.KEYDOWN:
            if event.key == pygame.K_ESCAPE:
                in_winner_screen = False

    screen.blit(win_image, (0, 0))
    pygame.display.flip()

pygame.quit()
