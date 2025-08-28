"""
Input management system
"""

import pygame
from typing import Dict, Set, Tuple
from ..utils.logger import Logger

class InputManager:
    """Manages keyboard and mouse input"""
    
    def __init__(self):
        self.logger = Logger()
        
        # Keyboard state
        self.keys_down: Set[int] = set()
        self.keys_pressed: Set[int] = set()  # Keys pressed this frame
        self.keys_released: Set[int] = set()  # Keys released this frame
        
        # Mouse state
        self.mouse_position = (0, 0)
        self.mouse_delta = (0, 0)
        self.last_mouse_position = (0, 0)
        self.mouse_buttons_down: Set[int] = set()
        self.mouse_buttons_pressed: Set[int] = set()
        self.mouse_buttons_released: Set[int] = set()
        self.mouse_wheel_delta = 0
        
        # Mouse capture
        self.mouse_captured = False
        
        self.logger.info("Input manager initialized")
    
    def handle_event(self, event):
        """Handle pygame events"""
        if event.type == pygame.KEYDOWN:
            if event.key not in self.keys_down:
                self.keys_pressed.add(event.key)
            self.keys_down.add(event.key)
        
        elif event.type == pygame.KEYUP:
            if event.key in self.keys_down:
                self.keys_released.add(event.key)
                self.keys_down.remove(event.key)
        
        elif event.type == pygame.MOUSEBUTTONDOWN:
            if event.button not in self.mouse_buttons_down:
                self.mouse_buttons_pressed.add(event.button)
            self.mouse_buttons_down.add(event.button)
        
        elif event.type == pygame.MOUSEBUTTONUP:
            if event.button in self.mouse_buttons_down:
                self.mouse_buttons_released.add(event.button)
                self.mouse_buttons_down.remove(event.button)
        
        elif event.type == pygame.MOUSEMOTION:
            self.mouse_position = event.pos
        
        elif event.type == pygame.MOUSEWHEEL:
            self.mouse_wheel_delta = event.y
    
    def update(self):
        """Update input state (call once per frame)"""
        # Clear frame-specific input
        self.keys_pressed.clear()
        self.keys_released.clear()
        self.mouse_buttons_pressed.clear()
        self.mouse_buttons_released.clear()
        self.mouse_wheel_delta = 0
        
        # Update mouse delta
        if self.mouse_captured:
            # In captured mode, use relative motion
            rel = pygame.mouse.get_rel()
            self.mouse_delta = rel
        else:
            # Calculate delta from position change
            self.mouse_delta = (
                self.mouse_position[0] - self.last_mouse_position[0],
                self.mouse_position[1] - self.last_mouse_position[1]
            )
        
        self.last_mouse_position = self.mouse_position
    
    # Keyboard methods
    def is_key_down(self, key: int) -> bool:
        """Check if a key is currently held down"""
        return key in self.keys_down
    
    def is_key_pressed(self, key: int) -> bool:
        """Check if a key was pressed this frame"""
        return key in self.keys_pressed
    
    def is_key_released(self, key: int) -> bool:
        """Check if a key was released this frame"""
        return key in self.keys_released
    
    # Mouse methods
    def get_mouse_position(self) -> Tuple[int, int]:
        """Get current mouse position"""
        return self.mouse_position
    
    def get_mouse_delta(self) -> Tuple[int, int]:
        """Get mouse movement delta"""
        return self.mouse_delta
    
    def is_mouse_button_down(self, button: int) -> bool:
        """Check if a mouse button is currently held down"""
        return button in self.mouse_buttons_down
    
    def is_mouse_button_pressed(self, button: int) -> bool:
        """Check if a mouse button was pressed this frame"""
        return button in self.mouse_buttons_pressed
    
    def is_mouse_button_released(self, button: int) -> bool:
        """Check if a mouse button was released this frame"""
        return button in self.mouse_buttons_released
    
    def get_mouse_wheel_delta(self) -> int:
        """Get mouse wheel scroll delta"""
        return self.mouse_wheel_delta
    
    # Mouse capture
    def set_mouse_captured(self, captured: bool):
        """Set mouse capture mode"""
        self.mouse_captured = captured
        if captured:
            pygame.mouse.set_visible(False)
            pygame.event.set_grab(True)
        else:
            pygame.mouse.set_visible(True)
            pygame.event.set_grab(False)
        
        self.logger.debug(f"Mouse capture: {captured}")
    
    def is_mouse_captured(self) -> bool:
        """Check if mouse is captured"""
        return self.mouse_captured
    
    # Convenience methods for common keys
    def is_w_pressed(self) -> bool:
        return self.is_key_down(pygame.K_w)
    
    def is_a_pressed(self) -> bool:
        return self.is_key_down(pygame.K_a)
    
    def is_s_pressed(self) -> bool:
        return self.is_key_down(pygame.K_s)
    
    def is_d_pressed(self) -> bool:
        return self.is_key_down(pygame.K_d)
    
    def is_space_pressed(self) -> bool:
        return self.is_key_down(pygame.K_SPACE)
    
    def is_shift_pressed(self) -> bool:
        return self.is_key_down(pygame.K_LSHIFT) or self.is_key_down(pygame.K_RSHIFT)
    
    def is_ctrl_pressed(self) -> bool:
        return self.is_key_down(pygame.K_LCTRL) or self.is_key_down(pygame.K_RCTRL)
    
    def is_escape_pressed(self) -> bool:
        return self.is_key_pressed(pygame.K_ESCAPE)
