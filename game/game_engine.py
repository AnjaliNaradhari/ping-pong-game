import pygame
from .paddle import Paddle
from .ball import Ball
import sys

# Colors
WHITE = (255, 255, 255)
BLACK = (0, 0, 0)

class GameEngine:
    def __init__(self, width, height):
        self.width = width
        self.height = height
        self.paddle_width = 10
        self.paddle_height = 100

        # Initialize paddles and ball
        self.player = Paddle(10, height // 2 - 50, self.paddle_width, self.paddle_height)
        self.ai = Paddle(width - 20, height // 2 - 50, self.paddle_width, self.paddle_height)
        self.ball = Ball(width // 2, height // 2, 7, 7, width, height)

        # Scores
        self.player_score = 0
        self.ai_score = 0
        self.winning_score = 5  # default, can change via replay option

        # Fonts
        pygame.font.init()
        self.font = pygame.font.SysFont("Arial", 30)
        self.large_font = pygame.font.SysFont("Arial", 74)

        # Initialize sound
        pygame.mixer.init()
        self.paddle_sound = pygame.mixer.Sound("sounds/paddle.wav")
        self.wall_sound = pygame.mixer.Sound("sounds/wall.wav")
        self.score_sound = pygame.mixer.Sound("sounds/score.wav")

    # Handle player input
    def handle_input(self):
        keys = pygame.key.get_pressed()
        if keys[pygame.K_w]:
            self.player.move(-10, self.height)
        if keys[pygame.K_s]:
            self.player.move(10, self.height)

    # Update game logic
    def update(self):
        self.ball.move()
        self.ai.auto_track(self.ball, self.height)

        # Ball collision with player paddle
        if self.ball.rect().colliderect(self.player.rect()):
            self.ball.velocity_x *= -1
            self.ball.x = self.player.rect().right
            self.paddle_sound.play()

        # Ball collision with AI paddle
        if self.ball.rect().colliderect(self.ai.rect()):
            self.ball.velocity_x *= -1
            self.ball.x = self.ai.rect().left
            self.paddle_sound.play()

        # Ball collision with top/bottom walls
        if self.ball.y <= 0 or self.ball.y + self.ball.size >= self.height:
            self.ball.velocity_y *= -1
            self.wall_sound.play()

        # Scoring
        if self.ball.x <= 0:
            self.ai_score += 1
            self.score_sound.play()
            self.ball.reset()
        elif self.ball.x >= self.width:
            self.player_score += 1
            self.score_sound.play()
            self.ball.reset()

    # Render game objects
    def render(self, screen):
        screen.fill(BLACK)

        # Draw paddles and ball
        pygame.draw.rect(screen, WHITE, self.player.rect())
        pygame.draw.rect(screen, WHITE, self.ai.rect())
        pygame.draw.ellipse(screen, WHITE, self.ball.rect())

        # Middle line
        pygame.draw.aaline(screen, WHITE, (self.width // 2, 0), (self.width // 2, self.height))

        # Draw scores
        player_text = self.font.render(str(self.player_score), True, WHITE)
        ai_text = self.font.render(str(self.ai_score), True, WHITE)
        screen.blit(player_text, (self.width // 4, 20))
        screen.blit(ai_text, (self.width * 3 // 4, 20))

    # Check for game over
    def check_game_over(self, screen):
        if self.player_score >= self.winning_score:
            self.show_game_over(screen, "Player Wins!")
            return True
        elif self.ai_score >= self.winning_score:
            self.show_game_over(screen, "AI Wins!")
            return True
        return False

    # Display game over screen
    def show_game_over(self, screen, message):
        screen.fill(BLACK)
        text = self.large_font.render(message, True, WHITE)
        screen.blit(text, (self.width // 2 - text.get_width() // 2, self.height // 2 - 50))
        pygame.display.flip()
        pygame.time.delay(2000)  # Pause 2 seconds
        # Show replay options
        self.winning_score = self.show_replay_options(screen)
        self.player_score = 0
        self.ai_score = 0
        self.ball.reset()

    # Show replay options
    def show_replay_options(self, screen):
        font = pygame.font.SysFont("Arial", 50)
        screen.fill(BLACK)
        screen.blit(font.render("Press 3, 5, or 7 to play again", True, WHITE), (50, 150))
        screen.blit(font.render("Press ESC to exit", True, WHITE), (150, 250))
        pygame.display.flip()

        while True:
            for event in pygame.event.get():
                if event.type == pygame.KEYDOWN:
                    if event.key == pygame.K_3:
                        return 3
                    elif event.key == pygame.K_5:
                        return 5
                    elif event.key == pygame.K_7:
                        return 7
                    elif event.key == pygame.K_ESCAPE:
                        pygame.quit()
                        sys.exit()
