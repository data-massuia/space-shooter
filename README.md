# Space Shooter

A classic top-down space shooter built with Python and Pygame. Dodge enemy ships, collect power-ups, and survive endless waves of increasingly difficult foes!

![Screenshot placeholder](screenshot.png)

## How to Play

1. Install Python 3 and Pygame: `pip install pygame`
2. Run: `python game.py`
3. Press **ENTER** to start
4. **Arrow keys / WASD** to move
5. **SPACE** to shoot (hold for auto-fire)
6. **ESC** to quit

## Features

- Endless waves with increasing difficulty
- Three enemy types: basic (1 HP), tough (3 HP), boss (15 HP, every 5 waves)
- Weapon power-ups: single → double → triple shot
- Extra life pickups
- Sine wave enemy movement patterns
- Scrolling starfield background
- Explosion effects
- HUD with score, wave counter, lives, and power level

## Tech Stack

- **Language:** Python 3
- **Game Library:** Pygame 2
- **Graphics:** Procedural (drawn with polygons and circles — no image files needed)

## What I Learned

- **Python syntax** — indentation-based, no curly braces or semicolons
- **Classes & OOP** — blueprints for Player, Enemy, Bullet objects
- **Inheritance** — `class Player(pygame.sprite.Sprite)` extends parent functionality
- **`self`** — Python's version of `this` in JavaScript
- **Sprite groups** — automatic update/draw/collision for collections of sprites
- **`pygame.sprite.groupcollide()`** — built-in rectangle collision detection
- **`if __name__ == "__main__"`** — Python entry point convention
- **List comprehension** — `[Star() for _ in range(100)]` shorthand

## Note

This is a desktop application, not a web app. It requires Python and Pygame installed locally to run.

---

Project 11 of 12 in my game dev learning journey.
