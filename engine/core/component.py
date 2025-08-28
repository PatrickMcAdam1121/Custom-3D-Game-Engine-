"""
Base component class for the component system
"""

class Component:
    """Base class for all components that can be attached to GameObjects"""
    
    def __init__(self):
        self.game_object = None
        self.enabled = True
    
    def on_attach(self):
        """Called when the component is attached to a game object"""
        pass
    
    def on_detach(self):
        """Called when the component is detached from a game object"""
        pass
    
    def update(self, delta_time: float):
        """Called every frame to update the component"""
        pass
    
    def start(self):
        """Called once when the component starts"""
        pass
    
    def destroy(self):
        """Called when the component is destroyed"""
        pass
