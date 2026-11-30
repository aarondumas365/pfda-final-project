import pygame
import random
import math

ENEMY_TYPES = [
    ("Skeleton", 1, 22, 5, 1, 0.90, 0.10, 0.10, (255, 255, 255), 1),
    ("Wizard", 3, 26, 12, 1, 0.95, 0.15, 0.15, (0, 0, 255), 3),
    ("Orc", 4, 70, 11, 3, 0.80, 0.00, 0.08, (0, 255, 0), 5),
]
UP = {"atk": 2, "mx": 12, "df": 1}

def fighter(name, hp, atk, df, acc, eva, crit, col):
    return dict(name=name, hp=hp, atk=atk, df=df, acc=acc, eva=eva, crit=crit, col=col, brace=False)

def spawn(w):
    s = 1 + 0.03 * (w - 1)
    budget = 2 + 0.9 * w ** 1.05
    pool = [e for e in ENEMY_TYPES if w >=e [5]]
    return [dict(n=e[0], hp=round(e[1] * s), mx=round(e[1] * s), atk=round(e[2] * s),
            df=round(e[3] * s), col=e[4]) for e in (random.choice(pool) for _ in range (1 + w // 2))] 

def new_game():
    return dict(w=1, hero=dict(hp=100, mx=100, atk=12, df=2), pots=3, brace=False,
                foes=spawn(1), log=[], kills=0, over=False)

def attack():
     if

def turn(wave: int):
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
        running = True
        while running:
            for event in pygame.event.get():
                if event.type == pygame.QUIT:
                    running = False
        pygame.quit()


if __name__ == "__main__":
    main()