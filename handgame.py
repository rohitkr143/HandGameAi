import cv2
from cvzone.HandTrackingModule import HandDetector
import pygame
import sys

# --- Game Setup ---
pygame.init()
WIDTH, HEIGHT = 800, 600
screen = pygame.display.set_mode((WIDTH, HEIGHT))
pygame.display.set_caption("Hand Tracking Game")
clock = pygame.time.Clock()

# Variables
paddle_w, paddle_h = 130, 20
paddle_x = WIDTH // 2
ball_pos, ball_speed = [WIDTH//2, HEIGHT//2], [7, 7]
score = 0
font = pygame.font.SysFont("Arial", 30, bold=True)

# --- Detector Setup ---

try:
    detector = HandDetector(detectionCon=0.8, maxHands=1)
    print("Detector Ready!")
except Exception as e:
    print(f"Detector Error: {e}")
    sys.exit()

cap = cv2.VideoCapture(0)

while True:
    success, img = cap.read()
    if not success: break
    
    img = cv2.flip(img, 1)
    
    # CVZone magic - No manual solutions needed
    hands, img = detector.findHands(img, draw=True)
    
    if hands:
        # lmList mein 21 points hote hain
        lmList = hands[0]['lmList'] 
        # Point 8 (Index Finger Tip) ki X position
        cursor = lmList[8] 
        paddle_x = int(cursor[0]) - (paddle_w // 2)

    # Paddle limits
    paddle_x = max(0, min(paddle_x, WIDTH - paddle_w))

    # Ball Physics
    ball_pos[0] += ball_speed[0]
    ball_pos[1] += ball_speed[1]

    if ball_pos[0] <= 10 or ball_pos[0] >= WIDTH - 10: ball_speed[0] *= -1
    if ball_pos[1] <= 10: ball_speed[1] *= -1

    # Paddle Collision
    rect = pygame.Rect(paddle_x, HEIGHT-40, paddle_w, paddle_h)
    if rect.collidepoint(ball_pos[0], ball_pos[1] + 10):
        ball_speed[1] *= -1
        score += 1

    if ball_pos[1] > HEIGHT:
        ball_pos, score = [WIDTH//2, HEIGHT//2], 0

    # Drawing
    screen.fill((30, 30, 30))
    pygame.draw.rect(screen, (0, 150, 255), rect, border_radius=10)
    pygame.draw.circle(screen, (255, 50, 50), (int(ball_pos[0]), int(ball_pos[1])), 12)
    screen.blit(font.render(f"Score: {score}", True, (255, 255, 255)), (20, 20))
    
    pygame.display.flip()
    cv2.imshow("Hand View", img)
    
    for event in pygame.event.get():
        if event.type == pygame.QUIT:
            pygame.quit(); sys.exit()
    if cv2.waitKey(1) & 0xFF == ord('q'): break
    clock.tick(60)

cap.release()
cv2.destroyAllWindows()