import pygame
import sys
import random
import time
import math
import os

# --- Khởi tạo Pygame ---
pygame.init()
pygame.mixer.init()

# --- HÀM LẤY ĐƯỜNG DẪN TÀI NGUYÊN (QUAN TRỌNG CHO FILE .EXE) ---
def resource_path(relative_path):
    """
    Lấy đường dẫn tuyệt đối đến tài nguyên, hoạt động cho cả môi trường phát triển (dev)
    và khi đã được đóng gói bằng PyInstaller.
    """
    try:
        # PyInstaller tạo một thư mục tạm và lưu đường dẫn trong biến _MEIPASS
        base_path = sys._MEIPASS
    except Exception:
        # Nếu không được đóng gói, dùng đường dẫn thông thường
        base_path = os.path.abspath(".")
    
    return os.path.join(base_path, relative_path)

# --- Cài đặt cơ bản ---
# Sử dụng cửa sổ không viền (NOFRAME) với kích thước màn hình desktop
try:
    info = pygame.display.Info()
    SCREEN_WIDTH = info.current_w
    SCREEN_HEIGHT = info.current_h
    screen = pygame.display.set_mode((SCREEN_WIDTH, SCREEN_HEIGHT), pygame.NOFRAME)
    print(f"Game đang chạy ở chế độ cửa sổ không viền ({SCREEN_WIDTH}x{SCREEN_HEIGHT}).")
except pygame.error as e:
    print(f"Lỗi khi khởi tạo màn hình: {e}")
    print("Game sẽ chạy ở chế độ cửa sổ 1280x720.")
    SCREEN_WIDTH, SCREEN_HEIGHT = 1280, 720
    screen = pygame.display.set_mode((SCREEN_WIDTH, SCREEN_HEIGHT))

pygame.display.set_caption("Russian Roulette - Laptop Edition")
clock = pygame.time.Clock()
FPS = 60

# --- Đường dẫn thư mục tài nguyên ---
ASSET_DIR = "assets"

# --- Màu sắc ---
WHITE = (255, 255, 255); BLACK = (0, 0, 0); RED = (200, 0, 0); RED_HOVER = (255, 50, 50)
GREEN = (0, 200, 0); GREEN_HOVER = (50, 255, 50); GRAY = (50, 50, 50); DARK_GRAY = (30, 30, 30)
LIGHT_GRAY = (100, 100, 100); BSOD_BLUE = (0, 0, 170); LAPTOP_SILVER = (220, 222, 224)
LAPTOP_SCREEN_BLUE = (50, 150, 255); BULLET_GOLD = (255, 215, 0); CASING_GRAY = (180, 180, 180)
REVOLVER_METAL = (150, 150, 150); REVOLVER_SHADOW = (100, 100, 100); WOOD_BROWN = (139, 69, 19)

# --- Fonts (Sử dụng hàm resource_path) ---
FONT_FILE = resource_path(os.path.join(ASSET_DIR, "font.ttf"))
try:
    title_font = pygame.font.Font(FONT_FILE, 90)
    warning_font = pygame.font.Font(FONT_FILE, 52)
    button_font = pygame.font.Font(FONT_FILE, 38)
    info_font = pygame.font.Font(FONT_FILE, 36)
    reveal_font = pygame.font.Font(FONT_FILE, 80)
    print(f"Đã tải font tùy chỉnh thành công: {FONT_FILE}")
except (pygame.error, FileNotFoundError):
    print(f"Cảnh báo: Không tìm thấy file font '{FONT_FILE}'. Sử dụng font mặc định.")
    title_font = pygame.font.Font(None, 90); warning_font = pygame.font.Font(None, 52)
    button_font = pygame.font.Font(None, 38); info_font = pygame.font.Font(None, 36)
    reveal_font = pygame.font.Font(None, 80)

try:
    bsod_font = pygame.font.SysFont("monospace", 18)
    print("Đã tải font 'monospace' của hệ thống cho màn hình BSOD.")
except pygame.error:
    print("Cảnh báo: Không tìm thấy font 'monospace'. Sử dụng font mặc định cho BSOD.")
    bsod_font = pygame.font.Font(None, 20)

# --- Hàm tiện ích âm thanh (Sử dụng hàm resource_path) ---
def load_sound(name):
    extensions = ['.mp3', '.wav', '.ogg']
    for ext in extensions:
        path = resource_path(os.path.join(ASSET_DIR, name + ext))
        try:
            sound = pygame.mixer.Sound(path)
            print(f"Đã tải âm thanh: {path}")
            return sound
        except (pygame.error, FileNotFoundError):
            continue
    print(f"Cảnh báo: Không tìm thấy file âm thanh cho '{name}' với các định dạng {extensions}")
    return None

def load_background_music(name):
    extensions = ['.mp3', '.wav', '.ogg']
    for ext in extensions:
        path = resource_path(os.path.join(ASSET_DIR, name + ext))
        try:
            pygame.mixer.music.load(path)
            print(f"Đã tải nhạc nền: {path}")
            pygame.mixer.music.play(-1)
            return True
        except (pygame.error, FileNotFoundError):
            continue
    print(f"Cảnh báo: Không tìm thấy file nhạc nền '{name}' với các định dạng {extensions}")
    return False

# --- Tải tài nguyên ---
spin_sound = load_sound('spin'); shot_sound = load_sound('shot'); safe_sound = load_sound('safe')
win_sound = load_sound('win'); cock_sound = load_sound('cock')
bsod_sound = load_sound('bsod') # Thêm âm thanh màn hình xanh
music_loaded = load_background_music('bgm')

try:
    troll_image_path = resource_path(os.path.join(ASSET_DIR, 'troll_face.jpg'))
    troll_image_original = pygame.image.load(troll_image_path).convert()
    img_h = SCREEN_HEIGHT
    img_w = int(troll_image_original.get_width() * (img_h / troll_image_original.get_height()))
    troll_image = pygame.transform.scale(troll_image_original, (img_w, img_h))
    print(f"Đã tải ảnh {troll_image_path} thành công.")
except (pygame.error, FileNotFoundError):
    print(f"Cảnh báo: Không tìm thấy file '{os.path.basename(troll_image_path)}'.")
    troll_image = None

try:
    icon_path = resource_path(os.path.join(ASSET_DIR, "icon.ico"))
    app_icon = pygame.image.load(icon_path)
    pygame.display.set_icon(app_icon)
    print(f"Đã tải và đặt icon thành công: {icon_path}")
except (pygame.error, FileNotFoundError):
    print("Cảnh báo: Không tìm thấy file 'icon.ico' trong thư mục 'assets'.")


# --- Biến trạng thái game ---
game_state = 'warning1'; turn = 0; MAX_TURNS = 5; chambers = [False] * 6
current_rotation = 0; target_rotation = 0; is_spinning = False; screen_shake = 0

# --- Lớp Particle cho hiệu ứng kính vỡ ---
class Particle:
    def __init__(self, x, y):
        self.x = x; self.y = y; self.vx = random.uniform(-2, 2); self.vy = random.uniform(-5, -1)
        self.size = random.randint(2, 5); self.color = random.choice([(200,200,200), (220,220,220), WHITE]); self.life = 60
    def update(self):
        self.x += self.vx; self.y += self.vy; self.vy += 0.1; self.life -= 1
    def draw(self, surface):
        if self.life > 0: pygame.draw.rect(surface, self.color, (self.x, self.y, self.size, self.size))
particles = []

# --- Các hàm tiện ích khác ---
def draw_text(text, font, color, surface, x, y, center=True):
    text_obj = font.render(text, True, color); text_rect = text_obj.get_rect()
    if center: text_rect.center = (x, y)
    else: text_rect.topleft = (x, y)
    surface.blit(text_obj, text_rect)

def draw_button(surface, rect, text, bg_color, hover_color, text_color, is_clicked=False):
    is_hovered = rect.collidepoint(pygame.mouse.get_pos()); current_color = hover_color if is_hovered else bg_color
    offset = 4 if is_clicked and is_hovered else 0
    pygame.draw.rect(surface, (0,0,0,50), (rect.x + 4, rect.y + 4, rect.width, rect.height), border_radius=15)
    pygame.draw.rect(surface, current_color, (rect.x + offset, rect.y + offset, rect.width, rect.height), border_radius=15)
    pygame.draw.rect(surface, (255,255,255,50), (rect.x + offset, rect.y + offset, rect.width, rect.height), 2, border_radius=15)
    draw_text(text, button_font, text_color, surface, rect.centerx + offset, rect.centery + offset)
    return rect, is_hovered

def reset_game():
    global turn, is_spinning, game_state, chambers, current_rotation, particles
    pygame.mouse.set_visible(True) 
    if bsod_sound: bsod_sound.stop()
    if music_loaded and not pygame.mixer.music.get_busy(): pygame.mixer.music.play(-1)
    turn = 0; is_spinning = False; game_state = 'playing'; chambers = [False] * 6; chambers[0] = True
    random.shuffle(chambers); current_rotation = random.randint(0, 360); particles = []

def fade(surface, speed=15):
    fade_surface = pygame.Surface((SCREEN_WIDTH, SCREEN_HEIGHT)); fade_surface.fill(BLACK)
    for alpha in range(0, 255, speed):
        fade_surface.set_alpha(alpha); screen.blit(surface, (0,0)); screen.blit(fade_surface, (0,0))
        pygame.display.flip(); pygame.time.delay(30)

def draw_bsod(surface):
    surface.fill(BSOD_BLUE)
    bsod_text = [
        "A problem has been detected and Windows has been shut down to prevent damage",
        "to your computer.", "", "PROCESS_INITIALIZATION_FAILED", "",
        "If this is the first time you've seen this Stop error screen,",
        "restart your computer. If this screen appears again, follow",
        "these steps:", "", "Check to make sure any new hardware or software is properly installed.",
        "If this is a new installation, ask your hardware or software manufacturer",
        "for any Windows updates you might need.", "", "If problems continue, disable or remove any newly installed hardware",
        "or software. Disable BIOS memory options such as caching or shadowing.",
        "If you need to use Safe Mode to remove or disable components, restart",
        "your computer, press F8 to select Advanced Startup Options, and then",
        "select Safe Mode.", "", "Technical information:", "",
        "*** STOP: 0x00000060 (0xF2N094C2,0x00000001,0x4FQ1ccc7,0x00000000)",
        "*** 4FQ.sys - Address FWTV1999 base at 454M5000, Datestamp 4d5dd88c",
        "", "Beginning dump of physical memory", "Physical memory dump complete.",
        "Contact your system administrator or technical support for further", "assistance."
    ]
    y_pos = 50
    for line in bsod_text:
        draw_text(line, bsod_font, WHITE, surface, 50, y_pos, center=False); y_pos += 22

def draw_stickman_scene(surface, is_shot=False):
    scene_area = pygame.Rect(0, 0, SCREEN_WIDTH // 2, SCREEN_HEIGHT)
    brick_w, brick_h = 80, 40
    for y in range(0, SCREEN_HEIGHT, brick_h):
        for x in range(0, scene_area.width, brick_w):
            offset = (y // brick_h) % 2 * (brick_w // 2)
            pygame.draw.rect(surface, (50, 40, 40), (x - offset, y, brick_w, brick_h))
            pygame.draw.rect(surface, (70, 60, 60), (x - offset, y, brick_w, brick_h), 1)
    table_y = scene_area.centery + 180
    pygame.draw.rect(surface, (101, 67, 33), (0, table_y, scene_area.width, SCREEN_HEIGHT - table_y))
    pygame.draw.line(surface, BLACK, (0, table_y), (scene_area.width, table_y), 5)
    spotlight = pygame.Surface((scene_area.width, SCREEN_HEIGHT), pygame.SRCALPHA)
    pygame.draw.ellipse(spotlight, (255, 255, 200, 40), (-100, -100, scene_area.width + 200, SCREEN_HEIGHT + 100))
    surface.blit(spotlight, (0,0))
    laptop_x = scene_area.centerx - 180; base_h = 15; screen_h = 130
    base_rect = pygame.Rect(laptop_x - 100, table_y - base_h, 200, base_h)
    pygame.draw.rect(surface, (180,180,180), base_rect, border_top_left_radius=5, border_top_right_radius=5)
    screen_rect = pygame.Rect(laptop_x - 95, table_y - base_h - screen_h, 190, screen_h)
    pygame.draw.rect(surface, LAPTOP_SILVER, screen_rect, border_top_left_radius=10, border_top_right_radius=10)
    pygame.draw.rect(surface, BLACK, screen_rect, 4, border_top_left_radius=10, border_top_right_radius=10)
    inner_screen_rect = pygame.Rect(laptop_x - 85, table_y - base_h - screen_h + 10, 170, screen_h - 20)
    pygame.draw.rect(surface, LAPTOP_SCREEN_BLUE, inner_screen_rect)
    logo_center = (laptop_x, table_y - base_h - screen_h / 2); pygame.draw.circle(surface, WHITE, logo_center, 15)
    pygame.draw.circle(surface, (255,255,255,100), logo_center, 20)
    if is_shot:
        crack_center = (inner_screen_rect.centerx, inner_screen_rect.centery)
        for _ in range(25):
            end_point = (crack_center[0] + random.randint(-60, 60), crack_center[1] + random.randint(-60, 60))
            pygame.draw.line(surface, WHITE, crack_center, end_point, random.randint(1, 3))
        for p in particles: p.update(); p.draw(surface)
    stickman_x = scene_area.centerx + 150; stickman_y = table_y
    head_pos = (stickman_x, stickman_y - 100); body_end_pos = (stickman_x, stickman_y - 20)
    pygame.draw.line(surface, WHITE, head_pos, body_end_pos, 15)
    pygame.draw.line(surface, WHITE, body_end_pos, (stickman_x - 20, stickman_y + 40), 15)
    pygame.draw.line(surface, WHITE, body_end_pos, (stickman_x + 20, stickman_y + 40), 15)
    pygame.draw.circle(surface, WHITE, head_pos, 25)
    gun_x, gun_y = stickman_x - 60, stickman_y - 70
    pygame.draw.line(surface, WHITE, (stickman_x, stickman_y - 60), (gun_x, gun_y), 15)
    pygame.draw.line(surface, WHITE, (stickman_x, stickman_y - 50), (gun_x, gun_y + 15), 15)
    pygame.draw.polygon(surface, LIGHT_GRAY, [(gun_x, gun_y), (gun_x - 100, gun_y - 10), (gun_x - 100, gun_y + 10), (gun_x, gun_y + 20)])
    pygame.draw.circle(surface, REVOLVER_SHADOW, (gun_x - 30, gun_y + 15), 18)
    pygame.draw.rect(surface, WOOD_BROWN, (gun_x - 10, gun_y + 20, 20, 35))
    pygame.draw.polygon(surface, WOOD_BROWN, [(gun_x-10, gun_y+55), (gun_x+10, gun_y+20), (gun_x+15, gun_y+55)])
    if is_shot:
        flash_poly = [(gun_x - 100, gun_y), (gun_x - 120, gun_y - 15), (gun_x - 105, gun_y), (gun_x - 120, gun_y + 15)]
        pygame.draw.polygon(surface, (255, 255, 0, 200), flash_poly)

def draw_hud(surface, current_turn, max_turns):
    hud_area = pygame.Rect((SCREEN_WIDTH * 3 // 4) - 150, 30, 300, 60)
    pygame.draw.rect(surface, (0,0,0,100), hud_area, border_radius=10)
    pygame.draw.rect(surface, LIGHT_GRAY, hud_area, 2, border_radius=10)
    start_x = hud_area.centerx - (max_turns * 45) / 2
    for i in range(max_turns):
        bullet_rect = pygame.Rect(start_x + i * 45, hud_area.centery - 20, 20, 40)
        casing_rect = pygame.Rect(start_x + i * 45, hud_area.centery - 10, 20, 30)
        if i < current_turn:
            pygame.draw.rect(surface, CASING_GRAY, casing_rect, border_radius=4)
            pygame.draw.rect(surface, DARK_GRAY, (casing_rect.x+5, casing_rect.y+5, 10, 10))
        else:
            pygame.draw.rect(surface, CASING_GRAY, casing_rect, border_radius=4)
            pygame.draw.polygon(surface, BULLET_GOLD, [(bullet_rect.left, bullet_rect.top + 15), (bullet_rect.right, bullet_rect.top + 15), (bullet_rect.centerx, bullet_rect.top)])

# --- Vòng lặp chính của game ---
running = True
while running:
    mouse_pos = pygame.mouse.get_pos(); mouse_click = False; is_mouse_pressed = pygame.mouse.get_pressed()[0]
    for event in pygame.event.get():
        if event.type == pygame.QUIT or (event.type == pygame.KEYDOWN and event.key == pygame.K_ESCAPE): running = False
        if event.type == pygame.MOUSEBUTTONDOWN and event.button == 1: mouse_click = True
    
    render_offset = [0,0]
    if screen_shake > 0:
        screen_shake -= 1; render_offset = [random.randint(-4, 4), random.randint(-4, 4)]

    temp_surface = screen.copy(); temp_surface.fill(DARK_GRAY)

    if game_state == 'warning1':
        draw_text("Game sẽ chạy ở chế độ toàn màn hình", warning_font, WHITE, temp_surface, SCREEN_WIDTH / 2, SCREEN_HEIGHT / 2 - 50)
        draw_text("để có trải nghiệm tốt nhất!", warning_font, WHITE, temp_surface, SCREEN_WIDTH / 2, SCREEN_HEIGHT / 2)
        draw_text("Nhấn chuột để tiếp tục...", info_font, LIGHT_GRAY, temp_surface, SCREEN_WIDTH / 2, SCREEN_HEIGHT - 50)
        if mouse_click: fade(temp_surface); game_state = 'warning2'

    elif game_state == 'warning2':
        draw_text("CẢNH BÁO!", title_font, RED, temp_surface, SCREEN_WIDTH / 2, 100)
        draw_text("Nếu bạn thua, ổ C của bạn sẽ bị xóa!", warning_font, WHITE, temp_surface, SCREEN_WIDTH / 2, SCREEN_HEIGHT / 2 - 50)
        draw_text("Hãy chuẩn bị cài lại Windows!", warning_font, WHITE, temp_surface, SCREEN_WIDTH / 2, SCREEN_HEIGHT / 2)
        draw_text("Nhấn chuột để chấp nhận rủi ro...", info_font, LIGHT_GRAY, temp_surface, SCREEN_WIDTH / 2, SCREEN_HEIGHT - 50)
        if mouse_click: fade(temp_surface); game_state = 'menu'
        
    elif game_state == 'menu':
        draw_text("Russian Roulette", title_font, WHITE, temp_surface, SCREEN_WIDTH / 2, 150)
        draw_text("Laptop Edition", title_font, WHITE, temp_surface, SCREEN_WIDTH / 2, 250)
        play_button_rect = pygame.Rect(SCREEN_WIDTH/2 - 100, 400, 200, 80)
        play_button, is_hovered = draw_button(temp_surface, play_button_rect, "CHƠI", GREEN, GREEN_HOVER, BLACK, is_mouse_pressed)
        if is_hovered and mouse_click: fade(temp_surface); reset_game()

    elif game_state == 'playing':
        draw_stickman_scene(temp_surface)
        pygame.draw.line(temp_surface, LIGHT_GRAY, (SCREEN_WIDTH // 2, 0), (SCREEN_WIDTH // 2, SCREEN_HEIGHT), 2)
        revolver_center = (SCREEN_WIDTH * 3 // 4, SCREEN_HEIGHT // 2)
        
        radius = 120; chamber_radius = 25
        pygame.draw.rect(temp_surface, REVOLVER_SHADOW, (revolver_center[0] - 150, revolver_center[1] - 180, 300, 250), border_radius=20)
        pygame.draw.rect(temp_surface, REVOLVER_METAL, (revolver_center[0] - 150, revolver_center[1] - 185, 300, 250), border_radius=20)
        pygame.draw.circle(temp_surface, (50,50,50), (revolver_center[0]+5, revolver_center[1]+5), radius + 5)
        pygame.draw.circle(temp_surface, REVOLVER_SHADOW, revolver_center, radius + 5)
        pygame.draw.circle(temp_surface, REVOLVER_METAL, revolver_center, radius)

        if is_spinning:
            current_rotation += 45
            if current_rotation >= target_rotation:
                current_rotation = target_rotation; is_spinning = False
                chamber_under_pin_index = round(((270 - (current_rotation % 360) + 360) % 360) / 60) % 6
                if chambers[chamber_under_pin_index]:
                    game_state = 'lose_animation'
                else:
                    if safe_sound: safe_sound.play()
                    turn += 1
                    if turn >= MAX_TURNS: game_state = 'win'
        
        for i in range(6):
            angle = math.radians(i * 60 + current_rotation)
            x = revolver_center[0] + radius * 0.7 * math.cos(angle); y = revolver_center[1] + radius * 0.7 * math.sin(angle)
            color = RED if chambers[i] else BLACK
            pygame.draw.circle(temp_surface, (0,0,0,100), (x+2,y+2), chamber_radius)
            pygame.draw.circle(temp_surface, color, (int(x), int(y)), chamber_radius)

        hammer_y = revolver_center[1] - radius - 5
        pygame.draw.polygon(temp_surface, LIGHT_GRAY, [(revolver_center[0] - 15, hammer_y), (revolver_center[0] + 15, hammer_y), (revolver_center[0] + 15, hammer_y - 25), (revolver_center[0], hammer_y - 35), (revolver_center[0] - 15, hammer_y - 25)])
        pygame.draw.line(temp_surface, RED, (revolver_center[0], hammer_y), (revolver_center[0], hammer_y + 20), 5)

        draw_hud(temp_surface, turn, MAX_TURNS)
        if not is_spinning:
            shoot_button_rect = pygame.Rect(revolver_center[0] - 140, SCREEN_HEIGHT - 100, 280, 60)
            shoot_button, is_hovered = draw_button(temp_surface, shoot_button_rect, "QUAY & BẮN", RED, RED_HOVER, WHITE, is_mouse_pressed)
            if is_hovered and mouse_click:
                if cock_sound: cock_sound.play()
                time.sleep(0.3); is_spinning = True
                target_chamber_slot = random.randint(0, 5)
                required_angle_mod_360 = (270 - target_chamber_slot * 60 + 360) % 360
                base_spin_amount = 720 + random.randint(0, 360)
                base_rotation = current_rotation + base_spin_amount
                current_angle_mod_360 = base_rotation % 360
                adjustment = (required_angle_mod_360 - current_angle_mod_360 + 360) % 360
                target_rotation = base_rotation + adjustment
                if spin_sound: spin_sound.play()
    
    elif game_state == 'lose_animation':
        pygame.mixer.music.stop(); 
        if shot_sound: shot_sound.play()
        screen_shake = 15
        if not particles:
            for _ in range(50): particles.append(Particle(SCREEN_WIDTH // 4, SCREEN_HEIGHT / 2 + 100))
        draw_stickman_scene(temp_surface, is_shot=True)
        game_state = 'lose_message'

    elif game_state == 'lose_message':
        draw_stickman_scene(temp_surface, is_shot=True)
        pygame.display.flip()
        time.sleep(1.5)
        fade(temp_surface)
        pygame.mouse.set_visible(False)
        temp_surface.fill(BLACK)
        draw_text("BẠN ĐÃ THUA!", title_font, RED, temp_surface, SCREEN_WIDTH / 2, SCREEN_HEIGHT / 2 - 50)
        draw_text("Đang xóa System32...", warning_font, WHITE, temp_surface, SCREEN_WIDTH / 2, SCREEN_HEIGHT / 2 + 50)
        screen.blit(temp_surface, (0,0))
        pygame.display.flip()
        
        # LOGIC MỚI: Phát âm thanh lỗi ở đây, đợi nó xong rồi mới chuyển cảnh
        if bsod_sound:
            bsod_sound.play()
            time.sleep(bsod_sound.get_length()) # Chờ âm thanh phát xong
        else:
            time.sleep(2) # Nếu không có âm thanh, chờ 2 giây như cũ
            
        game_state = 'bsod'

    elif game_state == 'bsod':
        # BỎ âm thanh ra khỏi đây, chỉ vẽ màn hình xanh
        draw_bsod(temp_surface); screen.blit(temp_surface, (0,0))
        pygame.display.flip(); time.sleep(30)
        game_state = 'reveal'

    elif game_state == 'reveal':
        pygame.mouse.set_visible(True) 
        temp_surface.fill(BLACK)
        if troll_image:
            img_rect = troll_image.get_rect(center=(SCREEN_WIDTH/2, SCREEN_HEIGHT/2))
            temp_surface.blit(troll_image, img_rect)
        
        draw_text("Đùa thôi! 😉", reveal_font, BLACK, temp_surface, SCREEN_WIDTH/2 + 4, 104)
        draw_text("Đùa thôi! 😉", WHITE, reveal_font, temp_surface, SCREEN_WIDTH/2, 100)
        
        play_again_rect = pygame.Rect(SCREEN_WIDTH/2 - 300, SCREEN_HEIGHT - 120, 250, 70)
        exit_rect = pygame.Rect(SCREEN_WIDTH/2 + 50, SCREEN_HEIGHT - 120, 250, 70)
        play_again_button, pa_hover = draw_button(temp_surface, play_again_rect, "Chơi lại", GREEN, GREEN_HOVER, BLACK, is_mouse_pressed)
        exit_button, e_hover = draw_button(temp_surface, exit_rect, "Thoát", RED, RED_HOVER, WHITE, is_mouse_pressed)

        if pa_hover and mouse_click: fade(temp_surface); reset_game()
        if e_hover and mouse_click: running = False

    elif game_state == 'win':
        pygame.mixer.music.stop(); 
        if spin_sound: spin_sound.stop()
        if safe_sound: safe_sound.stop()
        if win_sound: win_sound.play()
        game_state = 'win_final'

    elif game_state == 'win_final':
        draw_text("BẠN ĐÃ THẮNG!", title_font, GREEN, temp_surface, SCREEN_WIDTH / 2, 250)
        draw_text("Laptop của bạn vẫn an toàn... lần này.", info_font, WHITE, temp_surface, SCREEN_WIDTH / 2, 350)
        play_again_rect = pygame.Rect(SCREEN_WIDTH/2 - 125, 450, 250, 70)
        play_again_button, pa_hover = draw_button(temp_surface, play_again_rect, "Chơi lại", GREEN, GREEN_HOVER, BLACK, is_mouse_pressed)
        if pa_hover and mouse_click:
            if win_sound: win_sound.stop()
            fade(temp_surface); reset_game()

    screen.blit(temp_surface, (render_offset[0], render_offset[1]))
    pygame.display.flip()
    clock.tick(FPS)

pygame.quit()
sys.exit()

