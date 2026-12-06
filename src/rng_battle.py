import pygame
import random
import math
import sys

ENEMY_TYPES = { 
    "Skeleton": dict(cost=1, hp=22, atk=5, df=1, acc=0.90, eva=0.10, crit=0.10, col=(255, 255, 255), wave=1),
    "Wizard": dict(cost=3, hp=26, atk=12, df=1, acc=0.95, eva=0.15, crit=0.15, col=(0, 0, 255), wave=3),
    "Orc":  dict(cost=4, hp=70, atk=11, df=3, acc=0.80, eva=0.00, crit=0.08, col=(0, 255, 0), wave=5),
}
UPGRADES = {"attack": 2, "max_hp": 12, "defense": 1}

CRIT_MULTIPLIER = 1.75
POTION_HEAL = 0.35
WAVE_CLEAR_HEAL = 0.40
ENEMY_DEFEND_BELOW =  0.40
ENEMY_DEFEND_CHANCE = 0.25

def fighter(name, hp, atk, df, acc, eva, crit, col):
    return dict(name=name, hp=hp, atk=atk, df=df, acc=acc, eva=eva, crit=crit, col=col, brace=False)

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

def new_game():
    return dict(w=1, hero=fighter("Hero", 100, 12, 2, 0.92, 0.08, 0.12, (240, 210, 90)), pots=3, foes=spawn(1), log=[], kills=0, over=False)

def attack(attacker, target):
    hit_chance = max(0.10, min(0.95, attacker["accuracy"] - target["evasion"]))
    if random.random() > hit_chance:
        return f"{attacker['name']} misses"

    is_crit = random.random() < attacker["crit"]
    damage = attacker["attack"] * random.uniform(0.8, 1.2)

    if is_crit:
        damage *= CRIT_MULTIPLIER

    armor = target["defense"] * (2 if target["defending"] else 1)
    damage = max(a, round(damage - armor))

    target["hp"] = max(0, target["hp"] - damage)

    verb = "CRITS" if is_crit else "hits"
    return f"{attacker['name']} {verb} {target['name']} for {damage}"

def drink_potion(game):
    hero = game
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
    game = new_game
    while not game["game over"];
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

def load_sprite(game):
    try:
        image = pygame.image.load(f"art/{name.lower()}.png").convert_alpha()
        return pygame.transform.scale(image, SPRITE_SIZE)
    except (FileNotFoundError, pygame.error):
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
        art = {n: load(n) for n in ["Hero", ENEMY_TYPES]}
        running = True
        while running:
            for event in pygame.event.get():
                if event.type == pygame.QUIT:
                    running = False
        pygame.quit()


if __name__ == "__main__":
    main()