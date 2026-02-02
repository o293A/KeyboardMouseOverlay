"""
Keyboard & Mouse Overlay - Real-time transparent display
Windows Compatible - Click-through overlay
Version with simplified custom layout and interactive scale
"""

import sys
import json
import pygame
from pygame.locals import *
from pynput import keyboard, mouse
from pynput.keyboard import Key
import ctypes
import win32gui
import win32con
import win32api
from ctypes import windll
from threading import Thread
import time
import math

# Default configuration
DEFAULT_CONFIG = {
    "opacity": 0.85,
    "active_color": [100, 150, 255],
    "inactive_color": [40, 40, 50],
    "text_color": [220, 220, 220],
    "position_x": 50,
    "position_y": 50,
    "scale": 1.0,
    "dark_mode": True,
    "keyboard_layout": "AZERTY",
    "window_width": 700,
    "window_height": 300,
    "global_scale": 1.0  # Nouveau paramètre sauvegardé
}

class Config:
    """Configuration manager"""
    def __init__(self, filename="overlay_config.json"):
        self.filename = filename
        self.data = self.load()
    
    def load(self):
        try:
            with open(self.filename, 'r') as f:
                config = json.load(f)
                return {**DEFAULT_CONFIG, **config}
        except:
            return DEFAULT_CONFIG.copy()
    
    def save(self):
        with open(self.filename, 'w') as f:
            json.dump(self.data, f, indent=4)

class KeyboardVisualizer:
    """Keyboard visualization - simplified layout"""
    
    # GLOBAL SIZE VARIABLE (in percentage)
    GLOBAL_SCALE = 1.0  # Will be updated dynamically
    
    # Simplified custom layout
    CUSTOM_LAYOUT = [
        ['1', '2'],
        ['TAB', 'A', 'Z', 'E', 'R'],
        ['SHIFT', 'Q', 'S', 'D', 'F'],
        ['CTRL', 'SPACE']
    ]
    
    # Mapping from pynput keys to display
    KEY_MAP = {
        Key.tab: 'TAB',
        Key.shift: 'SHIFT', Key.shift_r: 'SHIFT',
        Key.ctrl_l: 'CTRL',  # Only left CTRL
        Key.space: 'SPACE'
    }
    
    def __init__(self, config):
        self.config = config
        self.active_keys = set()
        self.key_positions = {}
        self.key_sizes = {}
        # Load scale from config
        self.GLOBAL_SCALE = config.data.get('global_scale', 1.0)
        self.setup_layout()
    
    def update_scale(self, new_scale):
        """Updates scale and recalculates layout"""
        self.GLOBAL_SCALE = new_scale
        self.setup_layout()
    
    def setup_layout(self):
        """Calculates positions of all keys"""
        base_x = 10 * self.GLOBAL_SCALE
        base_y = 10 * self.GLOBAL_SCALE
        key_size = 55 * self.GLOBAL_SCALE
        spacing = 5 * self.GLOBAL_SCALE
        scale = self.config.data['scale']
        
        y_offset = base_y
        
        for row_idx, row in enumerate(self.CUSTOM_LAYOUT):
            if row_idx == 0:
                # First row (1 and 2) - centered
                total_width = 5 * key_size + 4 * spacing
                start_x = base_x + (total_width - (2 * key_size + spacing)) / 2
                x_offset = start_x
            elif row_idx == 3:
                # Last row (CTRL and SPACE)
                x_offset = base_x
            else:
                # Normal rows (5 keys)
                x_offset = base_x
            
            for key in row:
                width = key_size
                height = key_size
                
                # SPACE takes all remaining width
                if key == 'SPACE':
                    width = 4 * key_size + 3 * spacing
                
                self.key_positions[key] = (int(x_offset * scale), int(y_offset * scale))
                self.key_sizes[key] = (int(width * scale), int(height * scale))
                x_offset += width + spacing
            
            y_offset += key_size + spacing
    
    def on_press(self, key):
        """Callback on key press"""
        try:
            # Handle special keys & and é
            if hasattr(key, 'char') and key.char:
                if key.char == '&':
                    self.active_keys.add('1')
                    return
                elif key.char == 'é':
                    self.active_keys.add('2')
                    return
            
            key_char = key.char.upper() if hasattr(key, 'char') else None
            key_name = self.KEY_MAP.get(key, key_char)
            if key_name:
                self.active_keys.add(key_name)
        except:
            pass
    
    def on_release(self, key):
        """Callback on key release"""
        try:
            # Handle special keys & and é
            if hasattr(key, 'char') and key.char:
                if key.char == '&' and '1' in self.active_keys:
                    self.active_keys.remove('1')
                    return
                elif key.char == 'é' and '2' in self.active_keys:
                    self.active_keys.remove('2')
                    return
            
            key_char = key.char.upper() if hasattr(key, 'char') else None
            key_name = self.KEY_MAP.get(key, key_char)
            if key_name and key_name in self.active_keys:
                self.active_keys.remove(key_name)
        except:
            pass
    
    def draw(self, surface):
        """Draws keyboard on surface"""
        font = pygame.font.Font(None, int(28 * self.GLOBAL_SCALE * self.config.data['scale']))
        active_color = tuple(self.config.data['active_color'])
        inactive_color = tuple(self.config.data['inactive_color'])
        text_color = tuple(self.config.data['text_color'])
        
        for key, pos in self.key_positions.items():
            size = self.key_sizes[key]
            is_active = key in self.active_keys
            
            color = active_color if is_active else inactive_color
            rect = pygame.Rect(pos[0], pos[1], size[0], size[1])
            
            if is_active:
                glow_rect = rect.inflate(6 * self.GLOBAL_SCALE, 6 * self.GLOBAL_SCALE)
                pygame.draw.rect(surface, (*color, 100), glow_rect, border_radius=int(8 * self.GLOBAL_SCALE))
            
            pygame.draw.rect(surface, color, rect, border_radius=int(6 * self.GLOBAL_SCALE))
            pygame.draw.rect(surface, (80, 80, 100), rect, int(2 * self.GLOBAL_SCALE), border_radius=int(6 * self.GLOBAL_SCALE))
            
            text = font.render(key, True, text_color)
            text_rect = text.get_rect(center=rect.center)
            surface.blit(text, text_rect)

class MouseVisualizer:
    """Mouse visualization with improved direction detection"""
    
    DIAGONAL_THRESHOLD = 0.3
    
    def __init__(self, config):
        self.config = config
        self.mouse_pos = (0, 0)
        self.left_pressed = False
        self.right_pressed = False
        self.middle_pressed = False
        self.last_move_time = 0
        self.move_direction = (0, 0)
        self.is_diagonal = False
        self.raw_direction = (0, 0)
        # Load scale from config
        self.GLOBAL_SCALE = config.data.get('global_scale', 1.0)
    
    def update_scale(self, new_scale):
        """Met à jour le scale"""
        self.GLOBAL_SCALE = new_scale
    
    def on_move(self, x, y):
        """Callback lors du mouvement de la souris"""
        if self.mouse_pos != (0, 0):
            dx = x - self.mouse_pos[0]
            dy = y - self.mouse_pos[1]
            length = math.sqrt(dx*dx + dy*dy)
            
            if length > 2:
                norm_dx = dx / length
                norm_dy = dy / length
                
                self.raw_direction = (norm_dx, norm_dy)
                
                abs_dx = abs(norm_dx)
                abs_dy = abs(norm_dy)
                
                if abs_dx < self.DIAGONAL_THRESHOLD:
                    norm_dx = 0
                    norm_dy = 1 if dy > 0 else -1
                    self.is_diagonal = False
                elif abs_dy < self.DIAGONAL_THRESHOLD:
                    norm_dx = 1 if dx > 0 else -1
                    norm_dy = 0
                    self.is_diagonal = False
                else:
                    self.is_diagonal = True
                    if abs_dx > 0.7:
                        norm_dx = 1 if dx > 0 else -1
                        norm_dy = 0.5 if dy > 0 else -0.5
                    elif abs_dy > 0.7:
                        norm_dx = 0.5 if dx > 0 else -0.5
                        norm_dy = 1 if dy > 0 else -1
                    else:
                        norm_dx = 1 if dx > 0 else -1
                        norm_dy = 1 if dy > 0 else -1
                
                self.move_direction = (norm_dx, norm_dy)
                self.last_move_time = time.time()
        
        self.mouse_pos = (x, y)
    
    def on_click(self, x, y, button, pressed):
        """Callback lors d'un clic"""
        if button == mouse.Button.left:
            self.left_pressed = pressed
        elif button == mouse.Button.right:
            self.right_pressed = pressed
        elif button == mouse.Button.middle:
            self.middle_pressed = pressed
    
    def draw(self, surface):
        """Dessine la souris avec flèche centrée sous les boutons"""
        scale = self.config.data['scale'] * self.GLOBAL_SCALE
        
        mouse_x = 340 * scale
        mouse_y = 80 * scale
        
        mouse_width = 90 * scale
        mouse_height = 140 * scale
        
        active_color = tuple(self.config.data['active_color'])
        inactive_color = tuple(self.config.data['inactive_color'])
        text_color = tuple(self.config.data['text_color'])
        
        # Corps de la souris (fond)
        mouse_body = pygame.Rect(mouse_x, mouse_y, mouse_width, mouse_height)
        pygame.draw.rect(surface, (50, 50, 60), mouse_body, border_radius=int(15 * scale / self.config.data['scale']))
        pygame.draw.rect(surface, (80, 80, 100), mouse_body, int(3 * scale / self.config.data['scale']), border_radius=int(15 * scale / self.config.data['scale']))
        
        # Bouton GAUCHE
        left_button = pygame.Rect(mouse_x + 5 * scale / self.config.data['scale'], 
                                  mouse_y + 5 * scale / self.config.data['scale'], 
                                  (mouse_width-15 * scale / self.config.data['scale'])/2, 
                                  mouse_height * 0.35)
        left_color = active_color if self.left_pressed else inactive_color
        pygame.draw.rect(surface, left_color, left_button, border_radius=int(10 * scale / self.config.data['scale']))
        pygame.draw.rect(surface, (80, 80, 100), left_button, int(2 * scale / self.config.data['scale']), border_radius=int(10 * scale / self.config.data['scale']))
        
        # Bouton DROIT
        right_button = pygame.Rect(mouse_x + (mouse_width-10 * scale / self.config.data['scale'])/2 + 5 * scale / self.config.data['scale'], 
                                   mouse_y + 5 * scale / self.config.data['scale'], 
                                   (mouse_width-15 * scale / self.config.data['scale'])/2, 
                                   mouse_height * 0.35)
        right_color = active_color if self.right_pressed else inactive_color
        pygame.draw.rect(surface, right_color, right_button, border_radius=int(10 * scale / self.config.data['scale']))
        pygame.draw.rect(surface, (80, 80, 100), right_button, int(2 * scale / self.config.data['scale']), border_radius=int(10 * scale / self.config.data['scale']))
        
        # Molette
        wheel_rect = pygame.Rect(mouse_x + mouse_width/2 - 12*scale, 
                                mouse_y + 8 * scale / self.config.data['scale'], 
                                24*scale, 25*scale)
        wheel_color = active_color if self.middle_pressed else (60, 60, 70)
        pygame.draw.rect(surface, wheel_color, wheel_rect, border_radius=int(8 * scale / self.config.data['scale']))
        pygame.draw.rect(surface, (80, 80, 100), wheel_rect, int(2 * scale / self.config.data['scale']), border_radius=int(8 * scale / self.config.data['scale']))
        
        # ===== AJOUTER CE CODE ICI =====
        # Texte "Loïs B." sous la souris
        text_color = (70, 70, 80)  # Légèrement plus clair que le fond
        font_size = int(18 * scale)
        font = pygame.font.Font(None, font_size)
        
        text = font.render("Loïs B.", True, text_color)
        text_rect = text.get_rect()
        text_rect.centerx = mouse_x + mouse_width / 2
        text_rect.centery = mouse_y + mouse_height * 0.85
        
        surface.blit(text, text_rect)
        # ===== FIN DU CODE À AJOUTER =====

        # Flèche de direction
        current_time = time.time()
        if current_time - self.last_move_time < 0.3:
            arrow_center_x = mouse_x + mouse_width / 2
            arrow_center_y = mouse_y + mouse_height * 0.6
            
            angle = math.atan2(self.move_direction[1], self.move_direction[0])
            arrow_length = 40 * scale
            
            start_x = arrow_center_x - math.cos(angle) * (arrow_length / 3)
            start_y = arrow_center_y - math.sin(angle) * (arrow_length / 3)
            end_x = arrow_center_x + math.cos(angle) * (arrow_length * 2 / 3)
            end_y = arrow_center_y + math.sin(angle) * (arrow_length * 2 / 3)
            
            arrow_color = (255, 150, 0) if self.is_diagonal else (255, 200, 0)
            
            pygame.draw.line(surface, arrow_color, (start_x, start_y), 
                        (end_x, end_y), int(6*scale))
            
            arrow_head_length = 18 * scale
            arrow_head_angle = 0.5
            
            left_x = end_x - arrow_head_length * math.cos(angle - arrow_head_angle)
            left_y = end_y - arrow_head_length * math.sin(angle - arrow_head_angle)
            right_x = end_x - arrow_head_length * math.cos(angle + arrow_head_angle)
            right_y = end_y - arrow_head_length * math.sin(angle + arrow_head_angle)
            
            pygame.draw.polygon(surface, arrow_color, 
                            [(end_x, end_y), (left_x, left_y), (right_x, right_y)])

class OverlayWindow:
    """Fenêtre overlay principale"""
    
    def __init__(self):
        self.config = Config()
        self.running = True
        self.mode = "setup"
        self.esc_count = 0
        self.last_esc_time = 0
        
        # Input pour le scale
        self.scale_input_active = False
        self.scale_input_text = str(self.config.data.get('global_scale', 1.0))
        self.scale_input_rect = None
        
        # Initialisation Pygame
        pygame.init()
        
        # Dimensions de la fenêtre (depuis config)
        self.width = self.config.data['window_width']
        self.height = self.config.data['window_height']
        
        # Création de la fenêtre en mode setup (redimensionnable)
        self.screen = pygame.display.set_mode((self.width, self.height), RESIZABLE)
        pygame.display.set_caption("Keyboard & Mouse Overlay - Mode Configuration")
        
        # Récupération du handle de la fenêtre
        self.hwnd = pygame.display.get_wm_info()['window']
        
        # Visualiseurs
        self.keyboard = KeyboardVisualizer(self.config)
        self.mouse_viz = MouseVisualizer(self.config)
        
        # Démarrage des listeners
        self.start_listeners()
        
        # Position de la fenêtre
        self.set_position(self.config.data['position_x'], self.config.data['position_y'])
        
        # Clock pour FPS
        self.clock = pygame.time.Clock()
        
        print("=== MODE CONFIGURATION ===")
        print("Redimensionnez la fenêtre à votre guise")
        print("Cliquez sur le champ 'Scale' pour modifier la taille (0.1 à 1.0)")
        print("Appuyez sur ENTER pour verrouiller en mode overlay")
        print("Press ESC 3 times quickly to quit")
    
    def update_scale(self, new_scale):
        """Met à jour le scale global"""
        # Valider la valeur
        new_scale = max(0.5, min(1.0, new_scale))
        
        # Mettre à jour la config
        self.config.data['global_scale'] = new_scale
        
        # Mettre à jour les visualiseurs
        self.keyboard.update_scale(new_scale)
        self.mouse_viz.update_scale(new_scale)
        
        print(f"Scale mis à jour: {new_scale:.2f}")
    
    def setup_overlay(self):
        """Configure la fenêtre en overlay transparent click-through"""
        # Passer en mode sans bordure
        self.screen = pygame.display.set_mode((self.width, self.height), NOFRAME)
        pygame.display.set_caption("Keyboard & Mouse Overlay")
        self.hwnd = pygame.display.get_wm_info()['window']
        
        # Extended style to make window transparent and click-through
        extended_style = win32gui.GetWindowLong(self.hwnd, win32con.GWL_EXSTYLE)
        win32gui.SetWindowLong(self.hwnd, win32con.GWL_EXSTYLE,
                              extended_style | win32con.WS_EX_LAYERED | 
                              win32con.WS_EX_TRANSPARENT | win32con.WS_EX_TOPMOST)
        
        # Set transparency color (black = transparent)
        win32gui.SetLayeredWindowAttributes(self.hwnd, win32api.RGB(0, 0, 0), 0, 
                                           win32con.LWA_COLORKEY)
        
        # Always on top
        win32gui.SetWindowPos(self.hwnd, win32con.HWND_TOPMOST, 0, 0, 0, 0,
                             win32con.SWP_NOMOVE | win32con.SWP_NOSIZE)
        
        print("\n=== MODE OVERLAY ACTIF ===")
        print("Overlay is now locked")
        print("Press ESC 3 times quickly to quit")
    
    def set_position(self, x, y):
        """Sets window position"""
        win32gui.SetWindowPos(self.hwnd, 0, x, y, 0, 0, 
                             win32con.SWP_NOSIZE | win32con.SWP_NOZORDER)
    
    def start_listeners(self):
        """Starts keyboard and mouse listeners"""
        # Keyboard listener
        keyboard_listener = keyboard.Listener(
            on_press=self.keyboard.on_press,
            on_release=self.keyboard.on_release
        )
        keyboard_listener.daemon = True
        keyboard_listener.start()
        
        # Mouse listener
        mouse_listener = mouse.Listener(
            on_move=self.mouse_viz.on_move,
            on_click=self.mouse_viz.on_click
        )
        mouse_listener.daemon = True
        mouse_listener.start()
    
    def handle_esc_press(self):
        """Handles ESC presses (3 times to quit)"""
        current_time = time.time()
        
        # If more than 1 second since last ESC, reset
        if current_time - self.last_esc_time > 1.0:
            self.esc_count = 0
        
        self.esc_count += 1
        self.last_esc_time = current_time
        
        print(f"ESC pressed {self.esc_count}/3 times")
        
        if self.esc_count >= 3:
            print("Closing program...")
            self.running = False
    
    def run(self):
        """Main loop"""
        while self.running:
            # Event handling
            for event in pygame.event.get():
                if event.type == QUIT:
                    self.running = False
                
                elif event.type == MOUSEBUTTONDOWN and self.mode == "setup":
                    # Check if clicking on scale field
                    if self.scale_input_rect and self.scale_input_rect.collidepoint(event.pos):
                        self.scale_input_active = True
                        self.scale_input_text = ""
                    else:
                        self.scale_input_active = False
                
                elif event.type == KEYDOWN:
                    if self.scale_input_active and self.mode == "setup":
                        # Handle scale input
                        if event.key == K_RETURN:
                            try:
                                new_scale = float(self.scale_input_text)
                                self.update_scale(new_scale)
                                self.scale_input_text = f"{new_scale:.2f}"
                            except ValueError:
                                self.scale_input_text = str(self.config.data['global_scale'])
                            self.scale_input_active = False
                        elif event.key == K_BACKSPACE:
                            self.scale_input_text = self.scale_input_text[:-1]
                        elif event.unicode.isdigit() or event.unicode == '.':
                            if len(self.scale_input_text) < 4:  # Limit to 4 characters (e.g. 0.75)
                                self.scale_input_text += event.unicode
                    else:
                        if event.key == K_ESCAPE:
                            self.handle_esc_press()
                        
                        elif event.key == K_RETURN and self.mode == "setup":
                            # Save current size and scale
                            self.config.data['window_width'] = self.width
                            self.config.data['window_height'] = self.height
                            
                            # Switch to overlay mode
                            self.mode = "overlay"
                            self.setup_overlay()
                
                elif event.type == VIDEORESIZE and self.mode == "setup":
                    # Window resizing
                    self.width = event.w
                    self.height = event.h
                    self.screen = pygame.display.set_mode((self.width, self.height), RESIZABLE)
            
            # Clear screen
            if self.mode == "overlay":
                self.screen.fill((0, 0, 0))
            else:
                self.screen.fill((20, 20, 30))
            
            # Create surface with alpha
            overlay_surface = pygame.Surface((self.width, self.height), pygame.SRCALPHA)
            overlay_surface.fill((0, 0, 0, 0))
            
            # Draw keyboard
            self.keyboard.draw(overlay_surface)
            
            # Draw mouse
            self.mouse_viz.draw(overlay_surface)
            
            # Interface in setup mode
            if self.mode == "setup":
                font = pygame.font.Font(None, 36)
                font_small = pygame.font.Font(None, 28)
                
                # Main message
                text = font.render("Press ENTER to lock", True, (255, 255, 100))
                text_rect = text.get_rect(center=(self.width/2, self.height - 80))
                overlay_surface.blit(text, text_rect)
                
                # Scale input field
                scale_label = font_small.render("Scale (0.5-1.0):", True, (200, 200, 200))
                label_rect = scale_label.get_rect(center=(self.width/2 - 120, self.height - 40))
                overlay_surface.blit(scale_label, label_rect)
                
                # Input field rectangle
                input_width = 100
                input_height = 35
                self.scale_input_rect = pygame.Rect(self.width/2 - 20, self.height - 55, input_width, input_height)
                
                # Field color according to state
                input_color = (100, 150, 255) if self.scale_input_active else (60, 60, 80)
                border_color = (150, 200, 255) if self.scale_input_active else (100, 100, 120)
                
                pygame.draw.rect(overlay_surface, input_color, self.scale_input_rect, border_radius=8)
                pygame.draw.rect(overlay_surface, border_color, self.scale_input_rect, 2, border_radius=8)
                
                # Field text
                display_text = self.scale_input_text if self.scale_input_text else str(self.config.data['global_scale'])
                if self.scale_input_active:
                    display_text += "|"  # Cursor
                
                input_text = font_small.render(display_text, True, (255, 255, 255))
                input_text_rect = input_text.get_rect(center=self.scale_input_rect.center)
                overlay_surface.blit(input_text, input_text_rect)
            
            # Apply global opacity
            if self.mode == "overlay":
                overlay_surface.set_alpha(int(255 * self.config.data['opacity']))
            
            # Blit to main screen
            self.screen.blit(overlay_surface, (0, 0))
            
            # Display update
            pygame.display.flip()
            
            # Limit to 60 FPS
            self.clock.tick(60)
        
        # Configuration save
        self.config.save()
        pygame.quit()

def main():
    """Main entry point"""
    print("=== Keyboard & Mouse Overlay ===")
    print("Configuration loaded from overlay_config.json")
    print("\nStarting overlay...")
    
    try:
        overlay = OverlayWindow()
        overlay.run()
    except Exception as e:
        print(f"Erreur: {e}")
        import traceback
        traceback.print_exc()
    finally:
        print("Overlay closed.")

if __name__ == "__main__":
    main()