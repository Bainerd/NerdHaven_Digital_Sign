import pygame
from Laser import Laser
import os
import random

# File Importing (Changes Directory to Where the File is Saved)
os.chdir(os.path.dirname(os.path.abspath(__file__)))

ENABLE_AUDIO = True  # Set to False to disable sound be sure to set in Main.py as well

class Player(pygame.sprite.Sprite):
    def __init__(self, pos, constraint, speed):
        super().__init__()
        original_image = pygame.image.load("../Graphics/Player.png").convert_alpha()
        self.image = pygame.transform.scale(original_image, (108, 54))  # Make the player bigger
        self.rect = self.image.get_rect(midbottom=pos)
        self.speed = speed
        self.max_x_constraint = constraint
        self.ready = True
        self.laser_time = 0
        self.laser_cooldown = 600
        self.shoot_interval = 800  # Shoot every 0.8 seconds

        self.lasers = pygame.sprite.Group()
        
        self.laser_sound = pygame.mixer.Sound('../Audio/Laser.wav')
        self.laser_sound.set_volume(0.4)

        # AI control variables
        self.direction = random.choice([-1, 1])  # Start moving left or right randomly
        self.move_timer = pygame.time.get_ticks()
        self.shoot_timer = pygame.time.get_ticks()
        
        #print("AI initialized and running.")

    def ai_movement(self, enemy_bullets):
        """ AI stops before moving under a bullet and resumes afterward """
        current_time = pygame.time.get_ticks()
        dodge = False
        dodge_timer = 500  # AI stays still for 0.5 seconds before resuming movement

        # **Predict if AI will move under a bullet soon**
        for bullet in enemy_bullets:
            future_y_position = self.rect.y - 100  # Predict danger 100px ahead
            if bullet.rect.y > future_y_position:  # Detect bullet earlier
                if abs(bullet.rect.centerx - self.rect.centerx) < 40:  # Bullet is heading toward AI
                    dodge = True
                    self.move_timer = current_time + dodge_timer  # Pause movement
                    #print("AI: Stopping BEFORE moving under bullet!")
                    break  # Stop checking once we find a bullet in danger zone

        # **If dodging, stop moving to avoid running into bullets**
        if dodge:
            return  # AI stays still, avoiding movement into danger

        # **Move normally only after dodge time has passed**
        if current_time > self.move_timer:
            self.rect.x += self.speed * self.direction

            # Reverse direction if hitting screen edges
            if self.rect.left <= 0:
                self.direction = 1
            elif self.rect.right >= self.max_x_constraint:
                self.direction = -1

            # **Introduce Random Movement Pattern Every 1.5-3.5 Seconds**
            if current_time - self.move_timer > random.randint(1500, 3500):
                self.direction *= -1
                self.move_timer = current_time
                #print("AI: Random movement change.")

    def ai_shooting(self, enemies):
        """ AI shoots at the lowest enemy in its column """
        current_time = pygame.time.get_ticks()

        if self.ready and current_time - self.shoot_timer > self.shoot_interval:
            # **Find lowest enemy in AI’s column**
            target_enemy = None
            lowest_y = 0  # Track the lowest enemy's Y position

            for enemy in enemies:
                if abs(enemy.rect.centerx - self.rect.centerx) < 10:  # Narrower column check
                    if enemy.rect.y > lowest_y:  # Find the lowest one
                        lowest_y = enemy.rect.y
                        target_enemy = enemy

            # **Only shoot if the enemy is directly in line**
            if target_enemy:
                #print(f"AI: Shooting at enemy at ({target_enemy.rect.x}, {target_enemy.rect.y})")
                self.shoot_laser()
                self.shoot_timer = current_time

    def shoot_laser(self):
        """ Shoots a laser if AI is ready """
        if self.ready:
            self.ready = False
            self.laser_time = pygame.time.get_ticks()
            laser = Laser(self.rect.center, -8, self.rect.bottom)
            self.lasers.add(laser)
            if ENABLE_AUDIO:
                self.laser_sound.play()

    def recharge_laser(self):
        """ Reloads laser if cooldown time has passed """
        if not self.ready:
            current_time = pygame.time.get_ticks()
            if current_time - self.laser_time >= self.laser_cooldown:
                self.ready = True

    def update(self, enemy_bullets, enemies):
        self.ai_movement(enemy_bullets)  # AI dodges bullets
        self.ai_shooting(enemies)  # AI now targets the lowest enemy
        self.recharge_laser()  # Laser cooldown
        self.lasers.update()