"""
Collision detection system
"""

from abc import ABC, abstractmethod
from ..core.component import Component
from ..math.vector3 import Vector3
from ..utils.logger import Logger

class Collider(Component, ABC):
    """Base class for all colliders"""
    
    def __init__(self):
        super().__init__()
        self.is_trigger = False
        self.center = Vector3.zero()
        self.layer = 0
        self.logger = Logger()
    
    @abstractmethod
    def check_collision(self, other: 'Collider') -> bool:
        """Check collision with another collider"""
        pass
    
    @abstractmethod
    def get_bounds(self) -> tuple:
        """Get the bounds of this collider"""
        pass
    
    def get_world_center(self) -> Vector3:
        """Get the world space center of the collider"""
        if self.game_object:
            return self.game_object.transform.position + self.center
        return self.center
    
    def on_collision_enter(self, other: 'Collider'):
        """Called when collision starts"""
        pass
    
    def on_collision_stay(self, other: 'Collider'):
        """Called while collision continues"""
        pass
    
    def on_collision_exit(self, other: 'Collider'):
        """Called when collision ends"""
        pass

class BoxCollider(Collider):
    """Box-shaped collider"""
    
    def __init__(self, size: Vector3 = None):
        super().__init__()
        self.size = size if size else Vector3.one()
    
    def check_collision(self, other: 'Collider') -> bool:
        """Check collision with another collider"""
        if isinstance(other, BoxCollider):
            return self._check_box_box_collision(other)
        elif isinstance(other, SphereCollider):
            return self._check_box_sphere_collision(other)
        return False
    
    def _check_box_box_collision(self, other: 'BoxCollider') -> bool:
        """Check collision between two box colliders (AABB)"""
        # Get world positions and sizes
        pos1 = self.get_world_center()
        pos2 = other.get_world_center()
        
        # Apply transform scale to size
        size1 = self.size
        size2 = other.size
        
        if self.game_object:
            scale1 = self.game_object.transform.scale
            size1 = Vector3(size1.x * scale1.x, size1.y * scale1.y, size1.z * scale1.z)
        
        if other.game_object:
            scale2 = other.game_object.transform.scale
            size2 = Vector3(size2.x * scale2.x, size2.y * scale2.y, size2.z * scale2.z)
        
        # Calculate half extents
        half1 = size1 * 0.5
        half2 = size2 * 0.5
        
        # Check overlap on all axes
        return (abs(pos1.x - pos2.x) <= (half1.x + half2.x) and
                abs(pos1.y - pos2.y) <= (half1.y + half2.y) and
                abs(pos1.z - pos2.z) <= (half1.z + half2.z))
    
    def _check_box_sphere_collision(self, sphere: 'SphereCollider') -> bool:
        """Check collision between box and sphere"""
        box_center = self.get_world_center()
        sphere_center = sphere.get_world_center()
        
        # Get box size with scale
        size = self.size
        if self.game_object:
            scale = self.game_object.transform.scale
            size = Vector3(size.x * scale.x, size.y * scale.y, size.z * scale.z)
        
        half_size = size * 0.5
        
        # Find closest point on box to sphere center
        closest = Vector3(
            max(box_center.x - half_size.x, min(sphere_center.x, box_center.x + half_size.x)),
            max(box_center.y - half_size.y, min(sphere_center.y, box_center.y + half_size.y)),
            max(box_center.z - half_size.z, min(sphere_center.z, box_center.z + half_size.z))
        )
        
        # Check if distance is less than sphere radius
        distance = (sphere_center - closest).magnitude()
        
        # Get sphere radius with scale
        radius = sphere.radius
        if sphere.game_object:
            sphere_scale = sphere.game_object.transform.scale
            # Use maximum scale component for radius
            max_scale = max(sphere_scale.x, sphere_scale.y, sphere_scale.z)
            radius *= max_scale
        
        return distance <= radius
    
    def get_bounds(self) -> tuple:
        """Get the bounds of this collider as (min, max) vectors"""
        center = self.get_world_center()
        
        # Apply scale
        size = self.size
        if self.game_object:
            scale = self.game_object.transform.scale
            size = Vector3(size.x * scale.x, size.y * scale.y, size.z * scale.z)
        
        half_size = size * 0.5
        min_bounds = center - half_size
        max_bounds = center + half_size
        
        return (min_bounds, max_bounds)

class SphereCollider(Collider):
    """Sphere-shaped collider"""
    
    def __init__(self, radius: float = 0.5):
        super().__init__()
        self.radius = radius
    
    def check_collision(self, other: 'Collider') -> bool:
        """Check collision with another collider"""
        if isinstance(other, SphereCollider):
            return self._check_sphere_sphere_collision(other)
        elif isinstance(other, BoxCollider):
            return other._check_box_sphere_collision(self)
        return False
    
    def _check_sphere_sphere_collision(self, other: 'SphereCollider') -> bool:
        """Check collision between two sphere colliders"""
        center1 = self.get_world_center()
        center2 = other.get_world_center()
        
        # Get radii with scale
        radius1 = self.radius
        radius2 = other.radius
        
        if self.game_object:
            scale1 = self.game_object.transform.scale
            max_scale1 = max(scale1.x, scale1.y, scale1.z)
            radius1 *= max_scale1
        
        if other.game_object:
            scale2 = other.game_object.transform.scale
            max_scale2 = max(scale2.x, scale2.y, scale2.z)
            radius2 *= max_scale2
        
        # Check if distance between centers is less than sum of radii
        distance = (center1 - center2).magnitude()
        return distance <= (radius1 + radius2)
    
    def get_bounds(self) -> tuple:
        """Get the bounds of this collider as (min, max) vectors"""
        center = self.get_world_center()
        
        # Apply scale
        radius = self.radius
        if self.game_object:
            scale = self.game_object.transform.scale
            max_scale = max(scale.x, scale.y, scale.z)
            radius *= max_scale
        
        radius_vec = Vector3(radius, radius, radius)
        min_bounds = center - radius_vec
        max_bounds = center + radius_vec
        
        return (min_bounds, max_bounds)
