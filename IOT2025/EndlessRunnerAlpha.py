import pygame
import random

# --- Constants ---
SCREEN_WIDTH = 400
SCREEN_HEIGHT = 600
FPS = 60
WHITE = (255, 255, 255)
BLACK = (0, 0, 0)
BLUE = (0, 0, 255)
RED = (255, 0, 0)
GREEN = (0, 255, 0)
ORANGE = (255, 165, 0)

# --- Player (Car) Class ---
class Car(pygame.sprite.Sprite):
    def __init__(self):
        super().__init__()
        self.image = pygame.Surface((30, 60))
        self.image.fill(BLUE)
        self.rect = self.image.get_rect()
        self.rect.centerx = SCREEN_WIDTH // 2
        self.rect.bottom = SCREEN_HEIGHT - 50
        self.speed = 5

    def update(self):
        keys = pygame.key.get_pressed()
        if keys[pygame.K_LEFT]:
            self.rect.x -= self.speed
        if keys[pygame.K_RIGHT]:
            self.rect.x += self.speed
        
        if self.rect.left < 0:
            self.rect.left = 0
        if self.rect.right > SCREEN_WIDTH:
            self.rect.right = SCREEN_WIDTH

# --- Obstacle (Other Car) Class ---
class Obstacle(pygame.sprite.Sprite):
    def __init__(self):
        super().__init__()
        size = random.randint(30, 50)
        self.image = pygame.Surface((size, size * 1.5))
        self.image.fill(RED)
        self.rect = self.image.get_rect()
        self.rect.centerx = random.randint(0, SCREEN_WIDTH)
        self.rect.top = -size
        self.speed = 5

    def update(self):
        self.rect.y += self.speed
        if self.rect.top > SCREEN_HEIGHT:
            self.kill()

# --- QuestionBox Class ---
class QuestionBox(pygame.sprite.Sprite):
    def __init__(self):
        super().__init__()
        self.image = pygame.Surface((40, 40))
        self.image.fill(GREEN)
        self.rect = self.image.get_rect()
        self.rect.centerx = random.randint(0, SCREEN_WIDTH)
        self.rect.top = -40
        self.speed = 5

    def update(self):
        self.rect.y += self.speed
        if self.rect.top > SCREEN_HEIGHT:
            self.kill()

# --- Game Setup ---
pygame.init()
screen = pygame.display.set_mode((SCREEN_WIDTH, SCREEN_HEIGHT))
pygame.display.set_caption("Top-Down Endless Runner")
clock = pygame.time.Clock()

# Sprite groups
all_sprites = pygame.sprite.Group()
obstacles = pygame.sprite.Group()
question_boxes = pygame.sprite.Group()

# Create the player car
player_car = Car()
all_sprites.add(player_car)

# Game variables
score = 0
obstacle_spawn_timer = 0
question_box_spawn_timer = 0
spawn_rate_obstacle = 1000  # milliseconds
spawn_rate_qbox = 5000     # milliseconds

font = pygame.font.Font(None, 36)
small_font = pygame.font.Font(None, 24)

# --- Game State Variables & Questions ---
game_over = False
show_popup = False
is_invincible = False
invincible_end_time = 0
invincibility_duration = 5000 
# show_invincibility_popup is no longer needed as a separate state
# The invincibility message is now tied directly to is_invincible and its timer

# --- Cybersecurity questions ---
questions_data = {
    "What is a 'phishing' attack?": {
        "options": ["A. A type of malware", "B. A scam to steal data", "C. A secure coding method", "D. A network firewall"],
        "answer": "B"
    },
    "What is a VPN used for?": {
        "options": ["A. To slow down internet", "B. To make websites faster", "C. To encrypt network traffic", "D. To send emails"],
        "answer": "C"
    },
    "Which is a strong password?": {
        "options": ["A. 12345678", "B. password123", "C. aBc-78!dE", "D. YourName1"],
        "answer": "C"
    }
}
current_question_data = None

# --- Main Game Loop ---
running = True
while running:
    # --- Event Handling ---
    for event in pygame.event.get():
        if event.type == pygame.QUIT:
            running = False
        if event.type == pygame.KEYDOWN:
            if event.key == pygame.K_r and game_over:
                game_over = False
                score = 0
                all_sprites.empty()
                obstacles.empty()
                question_boxes.empty()
                player_car = Car()
                all_sprites.add(player_car)
                is_invincible = False
            
            # Handle multiple choice answers
            if show_popup:
                user_answer = None
                if event.key == pygame.K_a:
                    user_answer = "A"
                elif event.key == pygame.K_b:
                    user_answer = "B"
                elif event.key == pygame.K_c:
                    user_answer = "C"
                elif event.key == pygame.K_d:
                    user_answer = "D"
                
                if user_answer:
                    if user_answer == current_question_data["answer"]:
                        is_invincible = True
                        invincible_end_time = pygame.time.get_ticks() + invincibility_duration
                    show_popup = False
                    current_question_data = None

    # --- Game Logic (only if not game over and not showing pop-up) ---
    if not game_over and not show_popup:
        # Check if invincibility has run out
        if is_invincible and pygame.time.get_ticks() > invincible_end_time:
            is_invincible = False

        all_sprites.update()
        
        obstacle_spawn_timer += clock.get_time()
        if obstacle_spawn_timer > spawn_rate_obstacle:
            obstacle = Obstacle()
            all_sprites.add(obstacle)
            obstacles.add(obstacle)
            obstacle_spawn_timer = 0

        question_box_spawn_timer += clock.get_time()
        if question_box_spawn_timer > spawn_rate_qbox:
            q_box = QuestionBox()
            all_sprites.add(q_box)
            question_boxes.add(q_box)
            question_box_spawn_timer = 0

        # Collision with obstacles
        obstacle_hit = pygame.sprite.spritecollide(player_car, obstacles, True)
        if obstacle_hit:
            if is_invincible:
                is_invincible = False # End invincibility after one hit
            else:
                game_over = True
        
        # Collision with a question box
        q_box_hit = pygame.sprite.spritecollide(player_car, question_boxes, True)
        if q_box_hit:
            show_popup = True
            current_question_data = random.choice(list(questions_data.values()))
            
        score += 1

    # --- Rendering ---
    screen.fill(BLACK)
    for y in range(0, SCREEN_HEIGHT, 50):
        pygame.draw.line(screen, WHITE, (SCREEN_WIDTH // 3, y), (SCREEN_WIDTH // 3, y + 25), 5)
        pygame.draw.line(screen, WHITE, (SCREEN_WIDTH * 2 // 3, y), (SCREEN_WIDTH * 2 // 3, y + 25), 5)

    all_sprites.draw(screen)

    # NEW: Invincibility message in its old place
    # This renders if invincibility is active AND we are NOT showing the question popup
    if is_invincible and not show_popup:
        invincible_text = font.render("INVINCIBLE!", True, ORANGE)
        invincible_rect = invincible_text.get_rect(center=(SCREEN_WIDTH // 2, 50))
        screen.blit(invincible_text, invincible_rect)

    # Display score
    score_text = font.render(f"Score: {score}", True, WHITE)
    screen.blit(score_text, (10, 10))

    if game_over:
        game_over_text = font.render("Game Over! Press 'R' to Restart", True, WHITE)
        text_rect = game_over_text.get_rect(center=(SCREEN_WIDTH // 2, SCREEN_HEIGHT // 2))
        screen.blit(game_over_text, text_rect)

    # Pop-up window logic (Question Popup)
    if show_popup:
        overlay = pygame.Surface((SCREEN_WIDTH, SCREEN_HEIGHT), pygame.SRCALPHA)
        overlay.fill((0, 0, 0, 150))
        screen.blit(overlay, (0, 0))

        popup_rect = pygame.Rect(30, 150, SCREEN_WIDTH - 60, 200)
        pygame.draw.rect(screen, BLUE, popup_rect)
        pygame.draw.rect(screen, WHITE, popup_rect, 3)

        question_text_render = font.render(list(questions_data.keys())[0], True, WHITE)
        question_rect = question_text_render.get_rect(centerx=popup_rect.centerx, top=popup_rect.top + 20)
        screen.blit(question_text_render, question_rect)
        
        option_y = popup_rect.top + 80
        for option_text in current_question_data["options"]:
            option_surface = small_font.render(option_text, True, WHITE)
            option_rect = option_surface.get_rect(midleft=(popup_rect.left + 20, option_y))
            screen.blit(option_surface, option_rect)
            option_y += 30

    # --- Update Display ---
    pygame.display.flip()
    
    clock.tick(FPS)

# --- Quit Pygame ---
pygame.quit()