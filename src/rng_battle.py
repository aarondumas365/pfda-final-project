import pygame
import random
import math

ENEMY_TYPES = { 
    "Skeleton": dict(cost=1, hp=22, atk=5, df=1, acc=0.90, eva=0.10, crit=0.10, col=(255, 255, 255), wave=1),
    "Wizard": dict(cost=3, hp=26, atk=12, df=1, acc=0.95, eva=0.15, crit=0.15, col=(0, 0, 255), wave=3),
    "Orc":  dict(cost=4, hp=70, atk=11, df=3, acc=0.80, eva=0.00, crit=0.08, col=(0, 255, 0), wave=5),
}
    #("Skeleton", 1, 22, 5, 1, 0.90, 0.10, 0.10, (255, 255, 255), 1),
    #("Wizard", 3, 26, 12, 1, 0.95, 0.15, 0.15, (0, 0, 255), 3),
    #("Orc", 4, 70, 11, 3, 0.80, 0.00, 0.08, (0, 255, 0), 5),
    

UP = {"atk": 2, "mx": 12, "df": 1}

def fighter(name, hp, atk, df, acc, eva, crit, col):
    return dict(name=name, hp=hp, atk=atk, df=df, acc=acc, eva=eva, crit=crit, col=col, brace=False)

def spawn(w):
    s = 1 + 0.03 * (w - 1)
    budget = 2 + 0.9 * w ** 1.05
    pool = [e for e in ENEMY_TYPES if w >=e [5]]
    foes = []
    while True:
        ok = [n for n in pool[n]["cost"]]
        if not ok: return foes
        n = random.choices(ok, [1 + pool[k]["cost"] * w / 8 for k in ok])[0]
        e = pool[n]; budget -= e ["cost"]
        foes.append(fighter(n, round(e["hp"] * s), round(e["atk"] * s), round(e["df"] * s), e["acc"], e["eva"], e["col"]))

def new_game():
    return dict(w=1, hero=fighter("Hero", 100, 12, 2, 0.92, 0.08, 0.12, (240, 210, 90)), pots=3, foes=spawn(1), log=[], kills=0, over=False)

def attack(a, d): 
     if random.Random() > max(0.10, min(0.95, a["acc"]))
     crit = random.Random() < a["crit"]

def turn(g, act):
    return 2 + 0.9 * wave ** 1.05

def bot():
    g = new_game()
    while not g["over"]: turn(g, "heal" if g["hero"]["hp"] < 30 and g["pots"] else "attack")
    return g["w"]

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