"""
Physics world for collision detection and simulation
"""

from typing import List, Set, Tuple
from ..core.scene import Scene
from ..utils.logger import Logger
from .collider import Collider

class CollisionPair:
    """Represents a collision between two colliders"""
    
    def __init__(self, collider1: Collider, collider2: Collider):
        self.collider1 = collider1
        self.collider2 = collider2
        self.collision_time = 0.0  # How long the collision has been happening
    
    def __eq__(self, other):
        if not isinstance(other, CollisionPair):
            return False
        return ((self.collider1 == other.collider1 and self.collider2 == other.collider2) or
                (self.collider1 == other.collider2 and self.collider2 == other.collider1))
    
    def __hash__(self):
        # Create a hash that's the same regardless of order
        return hash(min(id(self.collider1), id(self.collider2))) + hash(max(id(self.collider1), id(self.collider2)))

class PhysicsWorld:
    """Physics simulation world"""
    
    def __init__(self):
        self.gravity = -9.81  # Gravity acceleration
        self.active_collisions: Set[CollisionPair] = set()
        self.logger = Logger()
        
        # Performance settings
        self.max_collision_checks_per_frame = 1000
        self.spatial_partitioning_enabled = False  # Simple broad phase optimization
        
        self.logger.info("Physics world initialized")
    
    def update(self, delta_time: float):
        """Update physics simulation"""
        # For now, we'll focus on collision detection
        # In a full physics engine, this would also handle:
        # - Rigidbody movement
        # - Force integration
        # - Constraint solving
        pass
    
    def detect_collisions(self, scene: Scene):
        """Detect collisions in the scene"""
        if not scene:
            return
        
        # Collect all colliders
        colliders = self._collect_colliders(scene)
        
        # Track new and continuing collisions
        current_collisions: Set[CollisionPair] = set()
        
        # Broad phase: simple O(n²) check
        # In a full engine, this would use spatial partitioning
        collision_checks = 0
        for i, collider1 in enumerate(colliders):
            if collision_checks >= self.max_collision_checks_per_frame:
                break
            
            for j, collider2 in enumerate(colliders[i + 1:], i + 1):
                collision_checks += 1
                
                # Skip if same object or same layer collision disabled
                if (collider1.game_object == collider2.game_object or
                    not self._should_check_collision(collider1, collider2)):
                    continue
                
                # Narrow phase: detailed collision check
                if collider1.check_collision(collider2):
                    collision_pair = CollisionPair(collider1, collider2)
                    current_collisions.add(collision_pair)
        
        # Process collision events
        self._process_collision_events(current_collisions)
        
        # Update active collisions
        self.active_collisions = current_collisions
    
    def _collect_colliders(self, scene: Scene) -> List[Collider]:
        """Collect all active colliders in the scene"""
        colliders = []
        for game_object in scene.game_objects:
            if game_object.active:
                collider = game_object.get_component(Collider)
                if collider and collider.enabled:
                    colliders.append(collider)
        return colliders
    
    def _should_check_collision(self, collider1: Collider, collider2: Collider) -> bool:
        """Determine if two colliders should be checked for collision"""
        # Skip if both are triggers (triggers don't collide with each other)
        if collider1.is_trigger and collider2.is_trigger:
            return False
        
        # Could add layer-based collision matrix here
        # For now, check all colliders
        return True
    
    def _process_collision_events(self, current_collisions: Set[CollisionPair]):
        """Process collision events (enter, stay, exit)"""
        # Find new collisions (enter events)
        new_collisions = current_collisions - self.active_collisions
        for collision in new_collisions:
            self._trigger_collision_enter(collision)
        
        # Find continuing collisions (stay events)
        continuing_collisions = current_collisions & self.active_collisions
        for collision in continuing_collisions:
            self._trigger_collision_stay(collision)
        
        # Find ended collisions (exit events)
        ended_collisions = self.active_collisions - current_collisions
        for collision in ended_collisions:
            self._trigger_collision_exit(collision)
    
    def _trigger_collision_enter(self, collision: CollisionPair):
        """Trigger collision enter events"""
        try:
            collision.collider1.on_collision_enter(collision.collider2)
            collision.collider2.on_collision_enter(collision.collider1)
            
            self.logger.debug(f"Collision enter: {collision.collider1.game_object.name} <-> {collision.collider2.game_object.name}")
        except Exception as e:
            self.logger.error(f"Error in collision enter event: {e}")
    
    def _trigger_collision_stay(self, collision: CollisionPair):
        """Trigger collision stay events"""
        try:
            collision.collider1.on_collision_stay(collision.collider2)
            collision.collider2.on_collision_stay(collision.collider1)
        except Exception as e:
            self.logger.error(f"Error in collision stay event: {e}")
    
    def _trigger_collision_exit(self, collision: CollisionPair):
        """Trigger collision exit events"""
        try:
            collision.collider1.on_collision_exit(collision.collider2)
            collision.collider2.on_collision_exit(collision.collider1)
            
            self.logger.debug(f"Collision exit: {collision.collider1.game_object.name} <-> {collision.collider2.game_object.name}")
        except Exception as e:
            self.logger.error(f"Error in collision exit event: {e}")
    
    def raycast(self, origin, direction, max_distance: float = float('inf')) -> dict:
        """Cast a ray and return the first hit"""
        # This is a simplified raycast implementation
        # A full implementation would use spatial partitioning for performance
        
        closest_hit = None
        closest_distance = max_distance
        
        # This would need to be implemented with proper ray-collider intersection tests
        # For now, return empty result
        return {
            'hit': False,
            'distance': 0.0,
            'point': None,
            'normal': None,
            'collider': None
        }
    
    def get_collision_count(self) -> int:
        """Get the number of active collisions"""
        return len(self.active_collisions)
