"""
Lighting system
"""

from ..core.component import Component
from ..math.vector3 import Vector3

class Light(Component):
    """Light component for scene lighting"""
    
    def __init__(self, light_type: str = "directional", color: Vector3 = None, intensity: float = 1.0):
        super().__init__()
        self.light_type = light_type  # "directional", "point", "spot"
        self.color = color if color else Vector3(1.0, 1.0, 1.0)
        self.intensity = intensity
        
        # Directional light properties
        self.direction = Vector3(0, -1, 0)  # Default down direction
        
        # Point light properties
        self.range = 10.0
        self.constant_attenuation = 1.0
        self.linear_attenuation = 0.09
        self.quadratic_attenuation = 0.032
        
        # Spot light properties
        self.inner_cone_angle = 30.0  # degrees
        self.outer_cone_angle = 45.0  # degrees
        
        # Shadow properties
        self.cast_shadows = True
        self.shadow_strength = 1.0
    
    def set_color(self, color: Vector3):
        """Set light color"""
        self.color = color
    
    def set_intensity(self, intensity: float):
        """Set light intensity"""
        self.intensity = max(0.0, intensity)
    
    def set_range(self, range_value: float):
        """Set light range (for point and spot lights)"""
        self.range = max(0.1, range_value)
    
    def set_direction(self, direction: Vector3):
        """Set light direction (for directional and spot lights)"""
        self.direction = direction.normalized()
    
    def set_spot_angles(self, inner_angle: float, outer_angle: float):
        """Set spot light cone angles in degrees"""
        self.inner_cone_angle = max(0.0, min(90.0, inner_angle))
        self.outer_cone_angle = max(self.inner_cone_angle, min(90.0, outer_angle))
    
    def get_effective_color(self) -> Vector3:
        """Get the effective color (color * intensity)"""
        return self.color * self.intensity
    
    def get_world_direction(self) -> Vector3:
        """Get the world space direction of the light"""
        if self.light_type in ["directional", "spot"]:
            if self.game_object:
                return self.game_object.transform.transform_direction(self.direction)
            else:
                return self.direction
        return Vector3(0, -1, 0)  # Default down direction
    
    def get_world_position(self) -> Vector3:
        """Get the world space position of the light"""
        if self.game_object:
            return self.game_object.transform.position
        return Vector3.zero()
    
    @staticmethod
    def create_directional(color: Vector3 = None, intensity: float = 1.0):
        """Create a directional light"""
        return Light("directional", color, intensity)
    
    @staticmethod
    def create_point(color: Vector3 = None, intensity: float = 1.0, range_value: float = 10.0):
        """Create a point light"""
        light = Light("point", color, intensity)
        light.set_range(range_value)
        return light
    
    @staticmethod
    def create_spot(color: Vector3 = None, intensity: float = 1.0, range_value: float = 10.0, 
                   inner_angle: float = 30.0, outer_angle: float = 45.0):
        """Create a spot light"""
        light = Light("spot", color, intensity)
        light.set_range(range_value)
        light.set_spot_angles(inner_angle, outer_angle)
        return light
    
    def update(self, delta_time: float):
        """Update light component"""
        # Update direction based on transform for directional and spot lights
        if self.light_type in ["directional", "spot"] and self.game_object:
            # The direction is handled by transform, so we can use the forward vector
            pass
