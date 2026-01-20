"""
Dodge the Enemy - Enhanced
A 2D arcade game built with Pygame for university coursework

Author: Student Submission
Date: January 2026
"""

import pygame
import random
import sys

# Initialize Pygame
pygame.init()

# ==================== CONSTANTS ====================
SCREEN_WIDTH = 600
SCREEN_HEIGHT = 400
FPS = 60

# Colors
WHITE = (255, 255, 255)
BLACK = (0, 0, 0)
RED = (220, 20, 60)
BLUE = (30, 144, 255)
GREEN = (50, 205, 50)
YELLOW = (255, 215, 0)
DARK_GRAY = (50, 50, 50)

# Game Settings
INITIAL_ENEMY_SPEED = 3
SPEED_INCREMENT = 0.5
SCORE_THRESHOLD_FOR_NEW_ENEMY = 5
POWERUP_DURATION = 300  # frames (5 seconds at 60 FPS)
POWERUP_SPAWN_CHANCE = 0.002  # probability per frame


# ==================== PLAYER CLASS ====================
class Player:
    """
    Represents the player character.
    Handles player movement, boundary constraints, and rendering.
    """
    
    def __init__(self, x, y):
        """Initialize player at given position"""
        self.width = 50
        self.height = 50
        self.x = x
        self.y = y
        self.speed = 5
        self.rect = pygame.Rect(self.x, self.y, self.width, self.height)
        
    def move_left(self):
        """Move player left within screen boundaries"""
        self.x -= self.speed
        if self.x < 0:
            self.x = 0
        self.update_rect()
        
    def move_right(self):
        """Move player right within screen boundaries"""
        self.x += self.speed
        if self.x > SCREEN_WIDTH - self.width:
            self.x = SCREEN_WIDTH - self.width
        self.update_rect()
        
    def update_rect(self):
        """Update collision rectangle to match current position"""
        self.rect.x = self.x
        self.rect.y = self.y
        
    def draw(self, screen):
        """Render player on screen"""
        pygame.draw.rect(screen, BLUE, self.rect)
        # Draw a simple "cockpit" detail
        cockpit = pygame.Rect(self.x + 15, self.y + 10, 20, 20)
        pygame.draw.rect(screen, WHITE, cockpit)


# ==================== ENEMY CLASS ====================
class Enemy:
    """
    Represents an enemy obstacle.
    Manages enemy spawning, falling behavior, speed scaling, and reset logic.
    """
    
    def __init__(self, base_speed):
        """Initialize enemy with random x position at top of screen"""
        self.width = 40
        self.height = 40
        self.base_speed = base_speed
        self.speed = base_speed
        self.x = random.randint(0, SCREEN_WIDTH - self.width)
        self.y = -self.height
        self.rect = pygame.Rect(self.x, self.y, self.width, self.height)
        
    def update(self):
        """Move enemy downward and update collision rectangle"""
        self.y += self.speed
        self.rect.y = self.y
        
    def is_off_screen(self):
        """Check if enemy has passed bottom of screen"""
        return self.y > SCREEN_HEIGHT
        
    def reset(self, new_base_speed):
        """Reset enemy to top with new random position and updated speed"""
        self.x = random.randint(0, SCREEN_WIDTH - self.width)
        self.y = -self.height
        self.base_speed = new_base_speed
        self.speed = new_base_speed
        self.rect.x = self.x
        self.rect.y = self.y
        
    def apply_speed_modifier(self, modifier):
        """Apply speed multiplier (used for power-ups)"""
        self.speed = self.base_speed * modifier
        
    def draw(self, screen):
        """Render enemy on screen"""
        pygame.draw.rect(screen, RED, self.rect)
        # Draw simple "eye" details
        eye1 = pygame.Rect(self.x + 8, self.y + 10, 8, 8)
        eye2 = pygame.Rect(self.x + 24, self.y + 10, 8, 8)
        pygame.draw.rect(screen, DARK_GRAY, eye1)
        pygame.draw.rect(screen, DARK_GRAY, eye2)


# ==================== POWERUP CLASS ====================
class PowerUp:
    """
    Represents a collectible power-up that slows down enemies.
    """
    
    def __init__(self):
        """Initialize power-up with random x position"""
        self.width = 30
        self.height = 30
        self.x = random.randint(0, SCREEN_WIDTH - self.width)
        self.y = -self.height
        self.speed = 2
        self.rect = pygame.Rect(self.x, self.y, self.width, self.height)
        self.active = False
        
    def update(self):
        """Move power-up downward"""
        self.y += self.speed
        self.rect.y = self.y
        
    def is_off_screen(self):
        """Check if power-up has passed bottom of screen"""
        return self.y > SCREEN_HEIGHT
        
    def reset(self):
        """Reset power-up to top with new random position"""
        self.x = random.randint(0, SCREEN_WIDTH - self.width)
        self.y = -self.height
        self.rect.x = self.x
        self.rect.y = self.y
        self.active = False
        
    def draw(self, screen):
        """Render power-up on screen with star shape approximation"""
        pygame.draw.rect(screen, YELLOW, self.rect)
        # Draw inner detail
        inner = pygame.Rect(self.x + 10, self.y + 10, 10, 10)
        pygame.draw.rect(screen, GREEN, inner)


# ==================== GAME CLASS ====================
class Game:
    """
    Main game controller.
    Manages game loop, state transitions, collision detection, scoring,
    difficulty progression, and rendering.
    """
    
    def __init__(self):
        """Initialize game components and state"""
        self.screen = pygame.display.set_mode((SCREEN_WIDTH, SCREEN_HEIGHT))
        pygame.display.set_caption("Dodge the Enemy - Enhanced")
        self.clock = pygame.time.Clock()
        
        # Game state
        self.running = True
        self.game_over = False
        self.score = 0
        self.current_speed = INITIAL_ENEMY_SPEED
        
        # Initialize player at bottom center
        player_x = SCREEN_WIDTH // 2 - 25
        player_y = SCREEN_HEIGHT - 70
        self.player = Player(player_x, player_y)
        
        # Initialize enemies list (start with 1)
        self.enemies = [Enemy(self.current_speed)]
        
        # Power-up system
        self.powerup = None
        self.powerup_active = False
        self.powerup_timer = 0
        
        # Font for text rendering
        self.font = pygame.font.Font(None, 36)
        self.small_font = pygame.font.Font(None, 24)
        
    def handle_events(self):
        """Process user input events"""
        for event in pygame.event.get():
            if event.type == pygame.QUIT:
                self.running = False
                
            # Restart game on 'R' key when game over
            if event.type == pygame.KEYDOWN:
                if event.key == pygame.K_r and self.game_over:
                    self.restart()
                    
    def handle_movement(self):
        """Process continuous key presses for player movement"""
        if not self.game_over:
            keys = pygame.key.get_pressed()
            if keys[pygame.K_LEFT]:
                self.player.move_left()
            if keys[pygame.K_RIGHT]:
                self.player.move_right()
                
    def update_enemies(self):
        """Update all enemies and check for scoring/difficulty increase"""
        if self.game_over:
            return
            
        # Apply power-up speed modifier if active
        speed_modifier = 0.5 if self.powerup_active else 1.0
        
        for enemy in self.enemies:
            enemy.apply_speed_modifier(speed_modifier)
            enemy.update()
            
            # Check if enemy passed player (score point)
            if enemy.is_off_screen():
                self.score += 1
                self.increase_difficulty()
                enemy.reset(self.current_speed)
                
    def update_powerup(self):
        """Manage power-up spawning, movement, and timer"""
        if self.game_over:
            return
            
        # Spawn power-up randomly
        if self.powerup is None and random.random() < POWERUP_SPAWN_CHANCE:
            self.powerup = PowerUp()
            
        # Update existing power-up
        if self.powerup is not None:
            self.powerup.update()
            
            # Check collision with player
            if self.player.rect.colliderect(self.powerup.rect):
                self.powerup_active = True
                self.powerup_timer = POWERUP_DURATION
                self.powerup = None
                
            # Remove if off screen
            elif self.powerup.is_off_screen():
                self.powerup = None
                
        # Update power-up timer
        if self.powerup_active:
            self.powerup_timer -= 1
            if self.powerup_timer <= 0:
                self.powerup_active = False
                
    def check_collisions(self):
        """Detect collision between player and any enemy"""
        if self.game_over:
            return
            
        for enemy in self.enemies:
            if self.player.rect.colliderect(enemy.rect):
                self.game_over = True
                break
                
    def increase_difficulty(self):
        """
        Progressively increase difficulty:
        - Increase enemy speed every point
        - Add new enemies at score thresholds
        """
        self.current_speed += SPEED_INCREMENT
        
        # Add new enemy at score milestones (max 5 enemies)
        if self.score % SCORE_THRESHOLD_FOR_NEW_ENEMY == 0 and len(self.enemies) < 5:
            self.enemies.append(Enemy(self.current_speed))
            
    def draw(self):
        """Render all game elements to screen"""
        # Clear screen
        self.screen.fill(BLACK)
        
        if not self.game_over:
            # Draw player
            self.player.draw(self.screen)
            
            # Draw enemies
            for enemy in self.enemies:
                enemy.draw(self.screen)
                
            # Draw power-up
            if self.powerup is not None:
                self.powerup.draw(self.screen)
                
            # Draw score
            score_text = self.small_font.render(f"Score: {self.score}", True, WHITE)
            self.screen.blit(score_text, (10, 10))
            
            # Draw enemy count
            enemy_count_text = self.small_font.render(f"Enemies: {len(self.enemies)}", True, WHITE)
            self.screen.blit(enemy_count_text, (10, 35))
            
            # Draw power-up indicator
            if self.powerup_active:
                powerup_text = self.small_font.render(
                    f"SLOW ACTIVE: {self.powerup_timer // 60}s", 
                    True, 
                    YELLOW
                )
                self.screen.blit(powerup_text, (SCREEN_WIDTH - 200, 10))
                
        else:
            # Draw game over screen
            game_over_text = self.font.render("GAME OVER", True, RED)
            score_text = self.font.render(f"Final Score: {self.score}", True, WHITE)
            restart_text = self.small_font.render("Press R to Restart", True, GREEN)
            
            # Center text on screen
            go_rect = game_over_text.get_rect(center=(SCREEN_WIDTH // 2, SCREEN_HEIGHT // 2 - 40))
            score_rect = score_text.get_rect(center=(SCREEN_WIDTH // 2, SCREEN_HEIGHT // 2 + 10))
            restart_rect = restart_text.get_rect(center=(SCREEN_WIDTH // 2, SCREEN_HEIGHT // 2 + 60))
            
            self.screen.blit(game_over_text, go_rect)
            self.screen.blit(score_text, score_rect)
            self.screen.blit(restart_text, restart_rect)
            
        # Update display
        pygame.display.flip()
        
    def restart(self):
        """Reset game to initial state"""
        self.game_over = False
        self.score = 0
        self.current_speed = INITIAL_ENEMY_SPEED
        
        # Reset player position
        player_x = SCREEN_WIDTH // 2 - 25
        player_y = SCREEN_HEIGHT - 70
        self.player = Player(player_x, player_y)
        
        # Reset enemies
        self.enemies = [Enemy(self.current_speed)]
        
        # Reset power-up
        self.powerup = None
        self.powerup_active = False
        self.powerup_timer = 0
        
    def run(self):
        """Main game loop"""
        while self.running:
            # Maintain 60 FPS
            self.clock.tick(FPS)
            
            # Process events and input
            self.handle_events()
            self.handle_movement()
            
            # Update game state
            self.update_enemies()
            self.update_powerup()
            self.check_collisions()
            
            # Render
            self.draw()
            
        # Clean up
        pygame.quit()
        sys.exit()


# ==================== MAIN ENTRY POINT ====================
if __name__ == "__main__":
    game = Game()
    game.run()
