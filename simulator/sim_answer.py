"""
Minibot 解答之書 OLED 模擬器
模擬 128x64 單色 OLED 上的拉霸機動畫效果

操作：
  R / 右鍵 / Space = 按下 btnR（開始拉霸 / 無動作）
  L / 左鍵         = 按下 btnL（返回待機畫面）
  ESC              = 退出
"""

import pygame
import random
import sys
import math

# --- 顯示設定 ---
OLED_W, OLED_H = 128, 64
SCALE = 6
WIN_W, WIN_H = OLED_W * SCALE, OLED_H * SCALE
FPS = 60

# --- 拉霸動畫參數（與 ESP32 端一致）---
SLOT_INITIAL_SPEED = 12.0
SLOT_DECEL_RATE    = 0.97
SLOT_SNAP_THRESHOLD = 0.3
SLOT_LINE_HEIGHT   = 20

# --- 顏色 ---
BLACK = (0, 0, 0)
WHITE = (255, 255, 255)

# --- 答案庫（與 Globals.cpp 同步）---
answers_pool = [
    "Yes", "No", "Ask again later", "Maybe", "Absolutely",
    "Don't bet on it", "Focus and ask", "It is certain", "Very likely", "Not now",
    "Go for it", "Wait for it", "Too early", "It is decisive", "Unlikely",
    "Believe in it", "Trust yourself", "Follow your heart", "Ignore the doubt", "Count on it",
    "Let it go", "Keep going", "Take a break", "Try harder", "Look closer",
    "Move on", "Start now", "Be patient", "Don't worry", "Stay calm",
    "Act now", "Think twice", "Take the risk", "Play it safe", "Seek advice",
    "Listen carefully", "Speak up", "Forgive", "Forget it", "Hold on",
    "Let go", "Change direction", "Stay put", "Explore", "Simplify",
    "Work harder", "Rest now", "Enjoy it", "Be bold", "Be kind",
    "Smile", "Breath deep", "Why not?", "Definitely", "Of course",
    "Never", "Always", "Sometimes", "Once more", "Enough",
    "It's time", "Not yet", "Soon", "Later", "Tomorrow",
    "Today", "Right now", "In a year", "Forget that", "Remember this",
    "Choose this", "Choose that", "Both", "Neither", "All in",
    "Step back", "Jump", "Walk away", "Run", "Stop",
    "Look up", "Look down", "Inside you", "Ask a friend", "Ask family",
    "Trust luck", "Hard work pays", "Dream big", "Wake up", "Sleep on it",
    "It will pass", "Good things coming", "Be ready", "Watch out", "Safe choice",
    "Wild guess", "Sure thing", "No way", "Possible", "Impossible",
    "Worth it", "Waste of time", "Big yes", "Small no", "Do it",
    "Don't do it", "Keep secret", "Tell everyone", "Help others", "Help yourself",
    "Be honest", "Tell a lie", "Stay true", "Fake it", "Make it",
    "Break it", "Fix it", "Leave it", "Take it", "Give it",
    "Save it", "Spend it", "Invest", "Wait and see", "Take charge",
    "Let other lead", "Cooperate", "Compete", "Win", "Learn",
    "Grow", "Shrink", "Expand", "Focus", "Distract",
    "Clear your mind", "Follow logic", "Follow instinct", "Be practical", "Be creative",
    "Serious", "Have fun", "Relax", "Hurry", "Slow down",
    "Speed up", "Turn left", "Turn right", "Go straight", "Go back",
    "New start", "End it", "Continue", "Pause", "Resume",
    "Accept it", "Reject it", "Fight", "Surrender", "Negotiate",
    "Demand", "Offer", "Ask nicely", "Just take it", "Wait",
    "See the signs", "Ignore signs", "Trust fate", "Make fate", "Destiny",
    "Luck", "Skill", "Effort", "Chance", "Choice",
    "Yes, please", "No, thanks", "Maybe later", "Right away", "Eventually",
    "Within weeks", "Within months", "Years away", "Any moment", "Never ever",
    "For sure", "I doubt it", "Who knows?", "Only you know", "Ask nature",
    "Look within", "Look without", "Seek truth", "Find peace", "Create joy",
    "Stars align", "Without doubt", "Signs say yes", "Not a chance", "Think again",
    "Wrong time", "Hard no", "Soft yes", "Next week", "In due time",
    "Before sunrise", "After the storm", "Take the leap", "Stay grounded", "Build slowly",
    "Move fast", "The moon knows", "Ask the wind", "Silence answers", "Stars whisper",
    "You already know", "Trust your gut", "Listen deeper", "Feel it out", "Make a list",
    "Call someone", "Write it down", "Read more", "Observe first", "Then decide",
    "One step", "Two steps back", "Leap of faith", "Steady pace", "Full speed",
    "Half measure", "Double down", "Triple check", "First ask why", "Then ask how",
    "Not this way", "Try another way", "Third option", "Hidden path", "Open door",
    "Closed chapter", "Fresh page", "Blank slate", "Old wisdom", "New idea",
    "Bold move", "Quiet power", "Gentle force", "Iron will", "Soft touch",
    "Bright side", "Dark horse", "Rising tide", "Calm waters", "Deep breath",
    "Eyes open", "Heart ready", "Mind sharp", "Soul knows", "Body says rest",
    "Time heals", "Time reveals", "Time is now", "Time will tell", "No rush",
    "Green light", "Red flag", "Yellow light", "Blue sky ahead", "Storm first",
    "Rain then sun", "Snow melts", "Spring comes", "Summer peak", "Autumn wisdom",
    "Winter rest", "Dawn breaks", "Dusk settles", "Midnight truth", "Noon clarity",
    "Embrace it", "Release it", "Cherish this", "Guard it well", "Share freely",
    "Stand firm", "Bend a little", "Stretch further", "Pull back", "Push through",
    "Rise above", "Dig deeper", "Aim higher", "Look further", "Think bigger",
    "Stay humble", "Stay hungry", "Stay curious", "Stay awake", "Stay present",
    "Almost there", "Long way still", "Halfway done", "Just begun", "Nearly over",
    "Begin again", "End well", "Finish strong", "Start small", "Dream large",
    "Tiny steps", "Giant leap", "Measured pace", "Wild run", "Quiet walk",
    "Sing loud", "Whisper soft", "Shout yes", "Murmur no", "Say nothing",
    "Pure chance", "Calculated risk", "Safe bet", "Long shot", "Sure win",
    "Surprise ahead", "Expected turn", "Plot twist", "Happy ending", "New chapter",
]

# --- XBM 書本圖（從 Globals.cpp 轉換）---
image_book_bytes = bytes([
    0x00,0x00,0x00,0x00,0x00,0x00,0x00,0x00,0x00,0x00,0x00,0x00,0x00,0x00,0x00,0x00,
    0x00,0xc0,0x1f,0x00,0xc0,0x3f,0x00,0x00,0x00,0x3c,0xe0,0x01,0x78,0xc0,0x01,0x00,
    0x00,0x06,0x00,0x0e,0x07,0x00,0x06,0x00,0x00,0x01,0x00,0xf0,0x00,0x00,0x08,0x00,
    0xc0,0x00,0x00,0x60,0x00,0x00,0x30,0x00,0xb8,0x00,0x00,0x60,0x00,0x00,0xf0,0x00,
    0xb8,0x00,0x00,0x60,0x00,0x00,0xf0,0x01,0xb8,0x00,0x00,0x60,0x00,0x00,0xf0,0x01,
    0xb8,0x00,0x00,0x60,0x00,0x00,0xd0,0x01,0xb8,0x70,0xc0,0x61,0xf0,0x7f,0xd0,0x01,
    0xb8,0x00,0x00,0x66,0x04,0x00,0xd1,0x01,0xb8,0x00,0x00,0x60,0x00,0x00,0xd0,0x01,
    0xb8,0x00,0x00,0x60,0x00,0x00,0xd0,0x01,0xb8,0x00,0x00,0x60,0x00,0x00,0xd0,0x01,
    0xb8,0x00,0x00,0x60,0x00,0x00,0xd0,0x01,0xb8,0x00,0x7f,0x60,0x00,0x03,0xd0,0x01,
    0xb8,0x18,0x00,0x23,0x18,0xc0,0xd1,0x01,0xb8,0x00,0x00,0x24,0x02,0x00,0xd0,0x01,
    0xb8,0x00,0x00,0x20,0x00,0x00,0xd0,0x01,0xb8,0x00,0x00,0x60,0x00,0x00,0xd0,0x01,
    0xb8,0x00,0x00,0x60,0x00,0x00,0xd0,0x01,0xb8,0x00,0x00,0x60,0x00,0x00,0xd0,0x01,
    0xb8,0xf0,0xe0,0x60,0xe0,0x27,0xd0,0x01,0xb8,0x00,0x00,0x66,0x0c,0x00,0xd1,0x01,
    0xb8,0x00,0x00,0x60,0x00,0x00,0xd0,0x01,0xb8,0x00,0x00,0x60,0x00,0x00,0xd0,0x01,
    0xb8,0x00,0x00,0x60,0x00,0x00,0xd0,0x01,0xb8,0x00,0x00,0x60,0x00,0x00,0xd0,0x01,
    0xb8,0x80,0xff,0x63,0xfc,0x1f,0xd0,0x01,0xb8,0xf8,0x00,0x6e,0x07,0xf0,0xd1,0x01,
    0xb8,0x8f,0xff,0xf0,0xf0,0x07,0xde,0x01,0xb8,0xfc,0xff,0x67,0xfe,0xff,0xd1,0x01,
    0xb8,0xff,0xff,0x0f,0xff,0xff,0xdf,0x01,0xf8,0x1f,0x00,0xf8,0x01,0x80,0xff,0x01,
    0xf8,0x00,0x00,0xf0,0x00,0x00,0xf0,0x01,0x08,0x00,0x00,0x00,0x00,0x00,0x00,0x01,
    0x00,0x00,0x00,0x00,0x00,0x00,0x00,0x00,0x00,0x00,0x00,0x00,0x00,0x00,0x00,0x00,
])
BOOK_W, BOOK_H = 59, 40


def decode_xbm(data: bytes, w: int, h: int) -> pygame.Surface:
    """將 XBM byte 陣列解碼為 pygame Surface"""
    surf = pygame.Surface((w, h))
    surf.fill(BLACK)
    bytes_per_row = (w + 7) // 8
    for y in range(h):
        for x in range(w):
            byte_idx = y * bytes_per_row + x // 8
            bit_idx = x % 8
            if byte_idx < len(data) and (data[byte_idx] >> bit_idx) & 1:
                surf.set_at((x, y), WHITE)
    return surf


class AnswerState:
    IDLE = 0
    SPINNING = 1
    REVEALED = 2


class Simulator:
    def __init__(self):
        pygame.init()
        self.screen = pygame.display.set_mode((WIN_W, WIN_H))
        pygame.display.set_caption("Minibot - Book of Answers Simulator")
        self.clock = pygame.time.Clock()

        self.oled = pygame.Surface((OLED_W, OLED_H))

        self.font_small = pygame.font.SysFont("Courier New", 9, bold=True)
        self.font_answer = pygame.font.SysFont("Georgia", 13, bold=True)

        self.book_surf = decode_xbm(image_book_bytes, BOOK_W, BOOK_H)

        self.state = AnswerState.IDLE
        self.current_answer = ""
        self.slot_target_index = 0
        self.slot_display_index = 0
        self.slot_offset = 0.0
        self.slot_speed = 0.0

    def handle_btn_r(self):
        if self.state == AnswerState.IDLE:
            self.slot_target_index = random.randint(0, len(answers_pool) - 1)
            self.current_answer = answers_pool[self.slot_target_index]
            self.slot_display_index = random.randint(0, len(answers_pool) - 1)
            self.slot_speed = SLOT_INITIAL_SPEED
            self.slot_offset = 0.0
            self.state = AnswerState.SPINNING

    def handle_btn_l(self):
        self.state = AnswerState.IDLE

    def draw_text_centered(self, text: str, y: int, font: pygame.font.Font):
        """在 OLED surface 上水平置中繪製白色文字"""
        rendered = font.render(text, False, WHITE)
        x = (OLED_W - rendered.get_width()) // 2
        self.oled.blit(rendered, (x, y - rendered.get_height() // 2))

    def draw_idle(self):
        self.oled.fill(BLACK)
        title = self.font_small.render("Book of Answers", False, WHITE)
        self.oled.blit(title, ((OLED_W - title.get_width()) // 2, 2))
        self.oled.blit(self.book_surf, (33, 13))
        hint = self.font_small.render("Press [R]", False, WHITE)
        self.oled.blit(hint, ((OLED_W - hint.get_width()) // 2, 54))

    def draw_spinning(self):
        self.oled.fill(BLACK)

        self.slot_offset += self.slot_speed
        self.slot_speed *= SLOT_DECEL_RATE

        while self.slot_offset >= SLOT_LINE_HEIGHT:
            self.slot_offset -= SLOT_LINE_HEIGHT
            self.slot_display_index = (self.slot_display_index + 1) % len(answers_pool)

        center_y = 32
        pix_shift = int(self.slot_offset)

        for i in range(-2, 3):
            idx = (self.slot_display_index + i) % len(answers_pool)
            y_pos = center_y + (i * SLOT_LINE_HEIGHT) - pix_shift
            if -14 < y_pos < 78:
                self.draw_text_centered(answers_pool[idx], y_pos, self.font_answer)

        pygame.draw.line(self.oled, WHITE, (10, 28), (118, 28))
        pygame.draw.line(self.oled, WHITE, (10, 44), (118, 44))

        if self.slot_speed < SLOT_SNAP_THRESHOLD:
            self.slot_display_index = self.slot_target_index
            self.state = AnswerState.REVEALED

    def draw_revealed(self):
        self.oled.fill(BLACK)
        self.draw_text_centered(self.current_answer, 32, self.font_answer)
        hint = self.font_small.render("[L] Back", False, WHITE)
        self.oled.blit(hint, (4, 55))

    def run(self):
        running = True
        while running:
            for event in pygame.event.get():
                if event.type == pygame.QUIT:
                    running = False
                elif event.type == pygame.KEYDOWN:
                    if event.key == pygame.K_ESCAPE:
                        running = False
                    elif event.key in (pygame.K_r, pygame.K_RIGHT, pygame.K_SPACE):
                        self.handle_btn_r()
                    elif event.key in (pygame.K_l, pygame.K_LEFT):
                        self.handle_btn_l()

            if self.state == AnswerState.IDLE:
                self.draw_idle()
            elif self.state == AnswerState.SPINNING:
                self.draw_spinning()
            else:
                self.draw_revealed()

            scaled = pygame.transform.scale(self.oled, (WIN_W, WIN_H))
            self.screen.blit(scaled, (0, 0))
            pygame.display.flip()
            self.clock.tick(FPS)

        pygame.quit()
        sys.exit()


if __name__ == "__main__":
    sim = Simulator()
    sim.run()
