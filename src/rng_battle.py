import pygame
import random
import math
import os
import sys

ENEMY_TYPES = { 
    "Skeleton": dict(cost=1, hp=22, attack=5, defense=1, accuracy=0.90, evasion=0.10, crit=0.10, color=(255, 255, 255), first_wave=1),
    "Wizard": dict(cost=3, hp=26, attack=12, defense=1, accuracy=0.95, evasion=0.15, crit=0.15, color=(0, 0, 255), first_wave=3),
    "Orc":  dict(cost=4, hp=70, attack=11, defense=3, accuracy=0.80, evasion=0.00, crit=0.08, color=(0, 255, 0), first_wave=5),
}
UPGRADES = {"attack": 2, "max_hp": 12, "defense": 1}

CRIT_MULTIPLIER = 1.75
POTION_HEAL = 0.35
WAVE_CLEAR_HEAL = 0.40
ENEMY_DEFEND_BELOW =  0.40
ENEMY_DEFEND_CHANCE = 0.25

def fighter(name, hp, attack, defense, accuracy, evasion, crit, color):
    return dict(name=name, hp=hp, max_hp=hp, attack=attack, defense=defense, accuracy=accuracy, evasion=evasion, crit=crit, color=color, defending=False)

def spawn(wave):
    stat_scale = 1 + 0.03 * (wave - 1)
    budget = 2 + 0.9 * wave ** 1.05
    available = {name: stats for name, stats in ENEMY_TYPES.items()
                if stats["first_wave"] <= wave}

    enemies = []
    while True:
        affordable = [name for name in available if available[name]["cost"] <= budget]
        if not affordable:
            return enemies

        weights = [1 + available[name]["cost"] * wave / 8 for name in affordable]
        name = random.choices(affordable, weights)[0]
        stats = available[name]
        budget -= stats["cost"]

        enemies.append(fighter(name, round(stats["hp"] * stat_scale), round(stats["attack"] * stat_scale), 
                               round(stats["defense"] * stat_scale), stats["accuracy"], stats["evasion"],
                               stats["crit"], stats["color"]))

def new_game():
    hero = fighter("Hero", 100, 12, 2, 0.92, 0.08, 0.12, (240, 210, 90))
    return dict(wave=1, hero=hero, potions=3, enemies=spawn(1), log=[], kills=0, game_over=False)

def attack(attacker, target):
    hit_chance = max(0.10, min(0.95, attacker["accuracy"] - target["evasion"]))
    if random.random() > hit_chance:
        return f"{attacker['name']} misses"

    is_crit = random.random() < attacker["crit"]
    damage = attacker["attack"] * random.uniform(0.8, 1.2)

    if is_crit:
        damage *= CRIT_MULTIPLIER

    armor = target["defense"] * (2 if target["defending"] else 1)
    damage = max(1, round(damage - armor))

    target["hp"] = max(0, target["hp"] - damage)

    verb = "CRITS" if is_crit else "hits"
    return f"{attacker['name']} {verb} {target['name']} for {damage}"

def drink_potion(game):
    hero = game["hero"]
    if game["potions"] < 1 or hero["hp"] == hero["max_hp"]:
        return False
    game["potions"] -= 1
    hero["hp"] = min(hero["max_hp"], hero["hp"] + round(hero["max_hp"] * POTION_HEAL))
    game["log"].append("Hero drinks a potion")
    return True

def start_next_wave(game):
    hero = game["hero"]
    game["wave"] += 1

    stat = random.choice(list(UPGRADES))
    hero[stat] += UPGRADES[stat]
    hero["hp"] = min(hero["max_hp"], hero["hp"] + round(hero["max_hp"] * WAVE_CLEAR_HEAL))

    game["enemies"] = spawn(game["wave"])
    game["log"].append(f"Wave {game['wave']}! (+{UPGRADES[stat]} {stat})")
    
def enemy_turn(game):
    hero = game["hero"]
    enemy = game["enemies"][0]

    is_hurt = enemy["hp"] < enemy ["max_hp"] * ENEMY_DEFEND_BELOW
    enemy["defending"] = is_hurt and random.random() < ENEMY_DEFEND_CHANCE

    if enemy["defending"]:
        game["log"].append(f"{enemy['name']} defends")
    else:
        game["log"].append(attack(enemy, hero))

    if hero["hp"] <=0:
        game["game_over"] = True


def take_turn(game, action):
    hero = game["hero"]
    enemy = game["enemies"][0]
    hero["defending"] = (action == "defend")

    if action == "heal":
        if not drink_potion(game):
            return

    elif action == "attack":
        game["log"].append(attack(hero, enemy))
        if enemy["hp"] <=0:
            game["enemies"].pop(0)
            game["kills"] += 1
            game["log"].append(f"{enemy["name"]} defeated")
            if not game["enemies"]:
                start_next_wave(game)
            return

        enemy_turn(game)

def bot():
    game = new_game()
    while not game["game over"]:
        low_health = game["hero"]["hp"] < 30
        take_turn(game, "heal" if low_health and game["potions"] else "attack")
    return game["wave"]


def balance_test():
    waves_reached = sorted(bot() for _ in range(2000))
    print("median wave:", waves_reached[1000],
          "| bottom 10%:", waves_reached[200], "| top 10%:", waves_reached[1800])

SPRITE_SIZE = (160, 220)
HERO_POSITION = (100, 130)
ENEMY_POSITION = (540, 130)

def load_sprite(name):
    path = os.path.join(os.path.dirname(os.path.abspath(__file__)), "art", f"{name.lower()}.png")
    try:
        image = pygame.image.load(path).convert_alpha()
        return pygame.transform.scale(image, SPRITE_SIZE)
    except (FileNotFoundError, pygame.error):
        return None

def load_background():
    path = os.path.join(os.path.dirname(os.path.abspath(__file__)), "art", "background.png")
    try:
        return pygame.transform.scale(pygame.image.load(path).convert(), (800, 600))
    except (FileNotFoundError, pygame.error) as error:
        return None

def draw_fighter(screen, fighter, sprites, position):
    x, y = position
    sprite = sprites.get(fighter["name"])
    if sprite:
        screen.blit(sprite, (x, y))
    else:
        pygame.draw.rect(screen, fighter["color"], (x, y, *SPRITE_SIZE))
        
    if fighter["defending"]:
        pygame.draw.rect(screen, (120, 180, 255), (x - 6, y -6, 172, 232), 3)

    bar_y = y + 230
    health_fraction = fighter["hp"] / fighter["max_hp"]
    pygame.draw.rect(screen, (80, 30, 30), (x, bar_y, 160, 14))

    pygame.draw.rect(screen, (80, 200, 100), (x, bar_y, 160 * health_fraction, 14))
    

def draw_text(screen, font, text, position):
    screen.blit(font.render(text, True, (230, 230, 240)), position)

    

def main():
        pygame.init()
        pygame.display.set_caption("RNG Battle")
        resoution = (800, 600)
        screen = pygame.display.set_mode(resoution)
        clock = pygame.time.Clock()
        font = pygame.font.SysFont(None, 28)
        scene = load_background()
        fullscreen = False

        sprites = {name: load_sprite(name) for name in ["Hero", *ENEMY_TYPES]}
        keys_to_actions = {pygame.K_1: "attack", pygame.K_2: "defend", pygame.K_3: "heal"}
        game = new_game()
        running = True
        while running:
            for event in pygame.event.get():
                if event.type == pygame.QUIT:
                    running = False
                elif event.type == pygame.KEYDOWN:
                    if event.type == pygame.K_ESCAPE:
                        return
                    elif game["game_over"] and event.key == pygame.K_r:
                        game = new_game()
                    elif not game["game_over"] and event.key in keys_to_actions:
                        take_turn(game, keys_to_actions[event.key])
                    elif event.key == pygame.K_F11:
                     pygame.display.toggle_fullscreen()
                     fullscreen = not fullscreen
                    elif event.key == pygame.K_ESCAPE and fullscreen:
                        pygame.display.toggle_fullscreen()
                        fullscreen = False
            hero = game["hero"]
            enemy = game["enemies"][0]
            screen.fill((14, 15, 20))
            if scene:
                screen.blit(scene, (0,0))
            draw_fighter(screen, hero, sprites, HERO_POSITION)
            draw_fighter(screen, enemy, sprites, ENEMY_POSITION)

            draw_text(screen, font, f"Wave {game['wave']}   Kills {game['kills']}   "
                                f"Enemies left {len(game['enemies'])} ({enemy['name']})", (20, 15))
            draw_text(screen, font, f"[1] Attack  [2] Defend  [3] Heal ({game['potions']})   "
                                f"ATK {hero['attack']}  DEF {hero['defense']}  "
                                f"HP {hero['hp']}/{hero['max_hp']}", (20, 43))
            for line_number, message in enumerate(game["log"][-6:]):
                draw_text(screen, font, message, (20, 430 + line_number * 24))
            if game["game_over"]:
                draw_text(screen, font, "DEFEAT - press R to restart", (270, 300))

            pygame.display.flip()
            clock.tick(60)

        pygame.quit()


if __name__ == "__main__":
    if "sim" in sys.argv:
        balance_test()
    else:
        main()