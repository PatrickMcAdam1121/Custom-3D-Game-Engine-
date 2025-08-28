"""
GameObject system with component-based architecture
"""

from typing import List, Optional, TypeVar, Type
from ..math.transform import Transform
from .component import Component
from ..utils.logger import Logger

T = TypeVar('T', bound=Component)

class GameObject:
    """Base class for all objects in the game world"""
    
    def __init__(self, name: str = "GameObject"):
        self.name = name
        self.tag = "Untagged"
        self.active = True
        self.transform = Transform()
        self.components: List[Component] = []
        self.scene = None
        self.logger = Logger()
    
    def add_component(self, component: Component):
        """Add a component to this game object"""
        if component not in self.components:
            self.components.append(component)
            component.game_object = self
            component.on_attach()
            self.logger.debug(f"Added component {type(component).__name__} to {self.name}")
    
    def remove_component(self, component: Component):
        """Remove a component from this game object"""
        if component in self.components:
            component.on_detach()
            component.game_object = None
            self.components.remove(component)
            self.logger.debug(f"Removed component {type(component).__name__} from {self.name}")
    
    def get_component(self, component_type: Type[T]) -> Optional[T]:
        """Get the first component of the specified type"""
        for component in self.components:
            if isinstance(component, component_type):
                return component
        return None
    
    def get_components(self, component_type: Type[T]) -> List[T]:
        """Get all components of the specified type"""
        return [comp for comp in self.components if isinstance(comp, component_type)]
    
    def has_component(self, component_type: Type[T]) -> bool:
        """Check if this game object has a component of the specified type"""
        return self.get_component(component_type) is not None
    
    def update(self, delta_time: float):
        """Update all components"""
        for component in self.components:
            if component.enabled:
                component.update(delta_time)
    
    def destroy(self):
        """Destroy this game object"""
        if self.scene:
            self.scene.remove_game_object(self)
        
        # Detach all components
        for component in self.components[:]:
            self.remove_component(component)
        
        self.logger.debug(f"Destroyed game object: {self.name}")
