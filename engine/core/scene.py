"""
Scene management system
"""

from typing import List, Optional
from .game_object import GameObject
from ..utils.logger import Logger

class Scene:
    """Represents a game scene containing game objects"""
    
    def __init__(self, name: str = "Untitled Scene"):
        self.name = name
        self.game_objects: List[GameObject] = []
        self.logger = Logger()
        self.is_loaded = False
    
    def add_game_object(self, game_object: GameObject):
        """Add a game object to the scene"""
        if game_object not in self.game_objects:
            self.game_objects.append(game_object)
            game_object.scene = self
            self.logger.debug(f"Added game object '{game_object.name}' to scene '{self.name}'")
    
    def remove_game_object(self, game_object: GameObject):
        """Remove a game object from the scene"""
        if game_object in self.game_objects:
            self.game_objects.remove(game_object)
            game_object.scene = None
            self.logger.debug(f"Removed game object '{game_object.name}' from scene '{self.name}'")
    
    def find_game_object(self, name: str) -> Optional[GameObject]:
        """Find a game object by name"""
        for obj in self.game_objects:
            if obj.name == name:
                return obj
        return None
    
    def find_game_objects_with_tag(self, tag: str) -> List[GameObject]:
        """Find all game objects with a specific tag"""
        return [obj for obj in self.game_objects if obj.tag == tag]
    
    def update(self, delta_time: float):
        """Update all game objects in the scene"""
        for game_object in self.game_objects:
            if game_object.active:
                game_object.update(delta_time)
    
    def on_load(self):
        """Called when the scene is loaded"""
        self.is_loaded = True
        self.logger.info(f"Scene '{self.name}' loaded")
    
    def on_unload(self):
        """Called when the scene is unloaded"""
        self.is_loaded = False
        self.logger.info(f"Scene '{self.name}' unloaded")

class SceneManager:
    """Manages scene loading and transitions"""
    
    def __init__(self):
        self.current_scene: Optional[Scene] = None
        self.logger = Logger()
    
    def load_scene(self, scene: Scene):
        """Load a new scene"""
        if self.current_scene:
            self.current_scene.on_unload()
        
        self.current_scene = scene
        scene.on_load()
        self.logger.info(f"Loaded scene: {scene.name}")
    
    def unload_current_scene(self):
        """Unload the current scene"""
        if self.current_scene:
            self.current_scene.on_unload()
            self.current_scene = None
