"""
Main Engine class that orchestrates all engine systems
"""

import pygame
from pygame.locals import *
from OpenGL.GL import *
from OpenGL.GLU import *
import time

from ..rendering.renderer import Renderer
from ..rendering.advanced_renderer import AdvancedRenderer
from ..rendering.gpu_features import GPUFeatures
from ..input.input_manager import InputManager
from ..physics.physics_world import PhysicsWorld
from ..resources.resource_manager import ResourceManager
from ..utils.logger import Logger
from .scene import SceneManager

class Engine:
    """Main engine class that manages all subsystems"""
    
    def __init__(self, width=1024, height=768, title="3D Game Engine"):
        self.width = width
        self.height = height
        self.title = title
        self.running = False
        self.clock = pygame.time.Clock()
        self.target_fps = 60
        self.delta_time = 0.0
        self.last_time = 0.0
        
        # Initialize logger
        self.logger = Logger()
        
        # Initialize subsystems
        self._initialize_display()
        
        # Initialize GPU features detection
        self.gpu_features = GPUFeatures()
        
        # Initialize renderer with GPU optimization
        if self.gpu_features.should_use_compute_shaders() and self.gpu_features.get_performance_tier() in ['high', 'medium']:
            self.renderer = AdvancedRenderer(width, height)
            self.logger.info("Using advanced GPU-accelerated renderer")
        else:
            self.renderer = Renderer(width, height)
            self.logger.info("Using standard renderer")
        
        self.input_manager = InputManager()
        self.physics_world = PhysicsWorld()
        self.resource_manager = ResourceManager()
        self.scene_manager = SceneManager()
        
        # Print GPU information
        self.gpu_features.print_gpu_info()
        
        self.logger.info(f"Engine initialized: {width}x{height}")
    
    def _initialize_display(self):
        """Initialize the display and OpenGL context"""
        pygame.display.set_mode((self.width, self.height), DOUBLEBUF | OPENGL)
        pygame.display.set_caption(self.title)
        
        # Enable depth testing
        glEnable(GL_DEPTH_TEST)
        glDepthFunc(GL_LESS)
        
        # Enable backface culling
        glEnable(GL_CULL_FACE)
        glCullFace(GL_BACK)
        
        # Set clear color (dark blue)
        glClearColor(0.1, 0.1, 0.2, 1.0)
        
        # Set viewport
        glViewport(0, 0, self.width, self.height)
    
    def run(self):
        """Main game loop"""
        self.running = True
        self.last_time = time.time()
        
        self.logger.info("Starting main game loop")
        
        while self.running:
            current_time = time.time()
            self.delta_time = current_time - self.last_time
            self.last_time = current_time
            
            # Handle events
            self._handle_events()
            
            # Update engine systems
            self.update()
            
            # Render frame
            self.render()
            
            # Maintain target FPS
            self.clock.tick(self.target_fps)
    
    def _handle_events(self):
        """Handle pygame events"""
        for event in pygame.event.get():
            if event.type == pygame.QUIT:
                self.shutdown()
            else:
                self.input_manager.handle_event(event)
    
    def update(self):
        """Update all engine systems"""
        # Update input
        self.input_manager.update()
        
        # Update current scene
        if self.scene_manager.current_scene:
            self.scene_manager.current_scene.update(self.delta_time)
        
        # Update physics
        self.physics_world.update(self.delta_time)
    
    def render(self):
        """Render the current frame"""
        # Clear buffers
        glClear(GL_COLOR_BUFFER_BIT | GL_DEPTH_BUFFER_BIT)
        
        # Render current scene
        if self.scene_manager.current_scene:
            self.renderer.render_scene(self.scene_manager.current_scene)
        
        # Swap buffers
        pygame.display.flip()
    
    def shutdown(self):
        """Shutdown the engine"""
        self.running = False
        self.logger.info("Engine shutdown requested")
    
    def get_fps(self):
        """Get current FPS"""
        return self.clock.get_fps()
