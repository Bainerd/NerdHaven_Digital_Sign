# Tutorial: https://youtu.be/o-6pADy5Mdg

import pygame, sys
from Player import Player
import Obstacle
from Alien import Alien, Extra
from Laser import Laser
from random import choice, randint
import os
from datetime import datetime, timedelta


# File Importing (Changes Directory to Where the File is Saved)
os.chdir(os.path.dirname(os.path.abspath(__file__)))
import random

ENABLE_AUDIO = True  # Set to False to disable sound be sure to set in Player.py as well

class Game:
    def __init__(self):
        # Game Window UI and Icon
        pygame .display.set_caption("Space Invaders")
        pygame_icon = pygame.image.load("../Graphics/Red.png")
        pygame.display.set_icon(pygame_icon)

        # Player Setup
        player_sprite = Player((screen_width / 2, screen_height), screen_width, 5)
        self.player = pygame.sprite.GroupSingle(player_sprite)

        # Health and Score Setup
        self.lives = 3
        self.live_surf = pygame.image.load("../Graphics/Player.png").convert_alpha()
        self.live_x_start_pos = screen_width - (self.live_surf.get_size()[0] * 2 + 20)
        self.score = 0
        self.font = pygame.font.Font("../Font/Pixeled.ttf", 20)

        # Obstacle Setup
        self.shape = Obstacle.shape
        self.block_size = 10
        self.blocks = pygame.sprite.Group()
        self.obstacle_amount = 4
        self.obstacle_x_positions = [num * (screen_width / self.obstacle_amount) for num in range(self.obstacle_amount)]
        self.create_multiple_obstacles(*self.obstacle_x_positions, x_start = screen_width / 15, y_start = screen_height - 250)

        # Alien Setup
        self.aliens = pygame.sprite.Group()
        self.alien_lasers = pygame.sprite.Group()
        self.alien_setup(rows = 6, cols = 8)
        self.alien_direction = 1

        # Extra Alien Setup
        self.extra = pygame.sprite.GroupSingle()
        self.extra_spawn_time = randint(400, 800)
        
        # Store Hours
        self.arcade_font = pygame.font.Font("../Font/Pixeled.ttf", 32)  # Load the font
        self.store_hours_text = [
        "NerdHaven Arcade",
        "Store Hours:",
        "Monday: Closed",
        "Tuesday: Closed",
        "Wednesday: 3pm - 11 pm",
        "Thursday: 3 pm - 11 pm",
        "Friday: 3 pm - 11 pm",
        "Saturday: 3 pm - 11 pm",
        "Sunday: Noon - 8 pm"
        ]

        # Audio
        if ENABLE_AUDIO:
            music = pygame.mixer.Sound("../Audio/Music.wav")
            music.set_volume(0.2)
            music.play(loops=-1)

            self.laser_sound = pygame.mixer.Sound('../Audio/Laser.wav')
            self.laser_sound.set_volume(0.2)

            self.explosion_sound = pygame.mixer.Sound('../Audio/Explosion.wav')
            self.explosion_sound.set_volume(0.5)

        
        #Stars
        self.stars = [{"x": random.randint(0, screen_width), "y": random.randint(0, screen_height), "speed": random.uniform(1, 3)}
              for _ in range(100)]  # Adjust star count if needed
    def update_stars(self):
        for star in self.stars:
            star["y"] += star["speed"]  # Move stars downward
            if star["y"] > screen_height:  # Reset star position
                star["y"] = 0
                star["x"] = random.randint(0, screen_width)

    def draw_stars(self):
        for star in self.stars:
            pygame.draw.circle(screen, (255, 255, 255), (int(star["x"]), int(star["y"])), 2)  # Draw small white stars

    def create_obstacle(self, x_start, y_start, offset_x):
        for row_index, row in enumerate(self.shape):
            for col_index, col in enumerate(row):
                if col == "x":
                    x = x_start + col_index * self.block_size + offset_x
                    y = y_start + row_index * self.block_size
                    block = Obstacle.Block(self.block_size, (241, 79, 80), x, y)
                    self.blocks.add(block)

    def create_multiple_obstacles(self, *offset, x_start, y_start):
        for offset_x in offset:
            self.create_obstacle(x_start, y_start, offset_x)

    def alien_setup(self, rows, cols, x_distance=60, y_distance=48, x_offset=70, y_offset=100):
        # Scale distances and offsets by 1.8x
        x_distance = int(x_distance * 1.8)
        y_distance = int(y_distance * 1.8)
        x_offset = int(x_offset * 1.8)
        y_offset = int(y_offset * 1.8)

        for row_index, row in enumerate(range(rows)):
            for col_index, col in enumerate(range(cols)):
                x = col_index * x_distance + x_offset
                y = row_index * y_distance + y_offset

                if row_index == 0: 
                    alien_sprite = Alien("Yellow", x, y)
                elif 1 <= row_index <= 2: 
                    alien_sprite = Alien("Green", x, y)
                else: 
                    alien_sprite = Alien("Red", x, y)

                self.aliens.add(alien_sprite)

    def alien_position_checker(self):
        all_aliens = self.aliens.sprites()
        for alien in all_aliens:
            if alien.rect.right >= screen_width:
                self.alien_direction = -1
                self.alien_move_down(2)
            elif alien.rect.left <= 0:
                self.alien_direction = 1
                self.alien_move_down(2)

    def alien_move_down(self, distance):
        if self.aliens:
            for alien in self.aliens.sprites():
                alien.rect.y += distance

    def alien_shoot(self):
        if self.aliens.sprites():
            random_alien = choice(self.aliens.sprites())
            laser_sprite = Laser(random_alien.rect.center, 6, screen_height)
            self.alien_lasers.add(laser_sprite)
            if ENABLE_AUDIO:
                self.laser_sound.play()

    def extra_alien_timer(self):
        self.extra_spawn_time -= 1
        if self.extra_spawn_time <= 0:
            self.extra.add(Extra(choice(["right", "left"]), screen_width, ))
            self.extra_spawn_time = randint(400, 800)

    def collision_checks(self):

        # Player Lasers
        if self.player.sprite.lasers:
            for laser in self.player.sprite.lasers:
                # Obstacle Collisions
                if pygame.sprite.spritecollide(laser, self.blocks, True):
                    laser.kill()

                # Alien Collisions
                aliens_hit = pygame.sprite.spritecollide(laser, self.aliens, True)
                if aliens_hit:
                    for alien in aliens_hit:
                        self.score += alien.value
                    screen.fill((255, 255, 255))
                    laser.kill()
                    if ENABLE_AUDIO:
                        self.explosion_sound.play()

                # Extra Collisions
                if pygame.sprite.spritecollide(laser, self.extra, True):
                    screen.fill((255, 255, 255))
                    self.score += 500
                    laser.kill()
                    if ENABLE_AUDIO:
                        self.explosion_sound.play()
        
        # Alien Lasers
        if self.alien_lasers:
            for laser in self.alien_lasers:
                # Obstacle Collisions
                if pygame.sprite.spritecollide(laser, self.blocks, True):
                    laser.kill()

                # Player Collisions
                if pygame.sprite.spritecollide(laser, self.player, False):
                    laser.kill()
                    screen.fill((122, 0, 0))
                    self.lives -= 1
                    
        # Aliens
        if self.aliens:
            for alien in self.aliens:
                # Obstacle Collisions
                pygame.sprite.spritecollide(alien, self.blocks, True)

                # Player Collisions
                if pygame.sprite.spritecollide(alien, self.player, True):
                    pygame.quit()
                    sys.exit()

    def display_lives(self):
        for live in range(self.lives - 1):
            x = self.live_x_start_pos + (live * (self.live_surf.get_size()[0] + 10))
            screen.blit(self.live_surf, (x, 8))

        if self.lives <= 0:
            print("Player ran out of lives! Resetting game...")
            self.reset_game()  # Reset instead of quitting

    def display_score(self):
        score_surf = self.font.render(f"Score: {self.score}", False, "White")
        score_rect = score_surf.get_rect(topleft = (10, -10))
        screen.blit(score_surf, score_rect)

    def victory_message(self):
        if not self.aliens.sprites():
            print("Aliens defeated! Respawning...")
            self.alien_setup(rows=6, cols=8)  # Restart alien wave

    def draw_store_hours(self):
        text_surface_list = [self.arcade_font.render(line, True, "White") for line in self.store_hours_text]
        
        # Calculate total text height
        total_height = sum(text.get_height() for text in text_surface_list)
        
        # Start drawing at a position centered vertically
        start_y = (screen_height - total_height) // 2

        for text_surface in text_surface_list:
            text_rect = text_surface.get_rect(center=(screen_width // 2, start_y))
            screen.blit(text_surface, text_rect)
            start_y += text_surface.get_height() + 5  # Move down for the next line

    def run(self):
        # Draw and Update All Sprite Groups
        self.update_stars()  # Move stars
        self.draw_stars()  # Draw stars
        self.player.update(self.alien_lasers, self.aliens.sprites())
        self.alien_lasers.update()
        self.extra.update()

        self.aliens.update(self.alien_direction)
        self.alien_position_checker()
        self.extra_alien_timer()
        self.collision_checks()

        self.player.sprite.lasers.draw(screen)
        self.player.draw(screen)
        self.blocks.draw(screen)
        self.aliens.draw(screen)
        self.alien_lasers.draw(screen)
        self.extra.draw(screen)
        self.display_lives()
        self.display_score()
        self.victory_message()
        self.draw_store_hours()
    def record_start_time(self):
        start_time = datetime.now()
        with open("TimeLog.log", "a") as log:
            log.write(f"Started at: {start_time.strftime('%Y-%m-%d %H:%M:%S')}\n")
    
    def log_uptime(self):
        current_time = datetime.now()
        elapsed_time = current_time - self.start_time
        formatted_elapsed = str(elapsed_time).split('.')[0]  # Format uptime as H:M:S
        log_entry = f"Start Time: {self.start_time.strftime('%Y-%m-%d %H:%M:%S')}, Uptime: {formatted_elapsed}\n"
        
        with open("TimeLog.log", "a") as log_file:
            log_file.write(log_entry)

    def reset_game(self):
        #print("Resetting game...")
        self.lives = 3  # Reset lives
        self.score = 0  # Reset score if needed

        # Reset player
        player_sprite = Player((screen_width / 2, screen_height), screen_width, 5)
        self.player = pygame.sprite.GroupSingle(player_sprite)

        # Reset obstacles
        self.blocks.empty()
        self.create_multiple_obstacles(*self.obstacle_x_positions, x_start=screen_width / 15, y_start=screen_height - 250)

        # Reset aliens
        self.aliens.empty()
        self.alien_setup(rows=6, cols=8)

        # Reset alien lasers
        self.alien_lasers.empty()

class CRT:
    def __init__(self):
        pass 

    def create_crt_lines(self):
        line_height = 3
        line_amount = int(screen_height / line_height)
        for line in range(line_amount):
            y_pos = line * line_height
            pygame.draw.line(screen, "Black", (0, y_pos), (screen_width, y_pos), 1)

    def draw(self):
        self.create_crt_lines()

if __name__ == "__main__":
    pygame.init()
    screen_width = 1080
    screen_height = 1920
    screen = pygame.display.set_mode((screen_width, screen_height))
    clock = pygame.time.Clock()
    game = Game()
    crt = CRT()
    ALIENLASER = pygame.USEREVENT + 1
    pygame.time.set_timer(ALIENLASER, 800)
    game.record_start_time()

    while True:
        try:
            for event in pygame.event.get():
                if event.type == pygame.KEYDOWN and event.key == pygame.K_ESCAPE:
                    print("Escape key pressed. Quitting...")
                    pygame.quit()
                    sys.exit()

                if event.type == ALIENLASER:
                    game.alien_shoot()

            screen.fill((30, 30, 30))
            game.run()
            crt.create_crt_lines()

            pygame.display.flip()
            clock.tick(60)

        except Exception as e:
            print("ERROR:", e)  # Print error but do NOT quit