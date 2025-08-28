#!/usr/bin/env python3
"""
Main entry point for the 3D Game Engine
"""

import sys
import os
import pygame
from engine.core.engine import Engine
from engine.utils.logger import Logger
from game.test_scene import TestScene

def setup_display():
    """Set up virtual display for headless environment"""
    if 'DISPLAY' not in os.environ:
        # Start Xvfb for virtual display
        import subprocess
        try:
            subprocess.Popen(['Xvfb', ':99', '-screen', '0', '1024x768x24'])
            os.environ['DISPLAY'] = ':99'
            # Give Xvfb time to start
            import time
            time.sleep(2)
        except Exception as e:
            print(f"Warning: Could not start virtual display: {e}")

def main():
    """Main function to initialize and run the game engine"""
    # Set up virtual display if needed
    setup_display()
    
    # Initialize logger
    logger = Logger()
    logger.info("Starting 3D Game Engine...")
    
    try:
        # Initialize Pygame
        pygame.init()
        
        # Create and configure the engine
        engine = Engine(width=1024, height=768, title="Custom 3D Game Engine")
        
        # Load the test scene
        test_scene = TestScene()
        engine.scene_manager.load_scene(test_scene)
        
        # Start the game loop
        engine.run()
        
    except Exception as e:
        logger.error(f"Engine error: {e}")
        sys.exit(1)
    finally:
        pygame.quit()
        logger.info("Engine shutdown complete")

if __name__ == "__main__":
    main()
