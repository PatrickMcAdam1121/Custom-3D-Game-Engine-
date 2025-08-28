"""
Transform component for position, rotation, and scale
"""

from .vector3 import Vector3
from .quaternion import Quaternion
from .matrix4 import Matrix4

class Transform:
    """Transform class that combines position, rotation, and scale"""
    
    def __init__(self, position=None, rotation=None, scale=None):
        self.position = position if position else Vector3.zero()
        self.rotation = rotation if rotation else Quaternion.identity()
        self.scale = scale if scale else Vector3.one()
        
        # Cache for transformation matrix
        self._matrix_dirty = True
        self._cached_matrix = None
    
    def __str__(self):
        return f"Transform(pos={self.position}, rot={self.rotation}, scale={self.scale})"
    
    def translate(self, translation: Vector3):
        """Translate by the given vector"""
        self.position = self.position + translation
        self._mark_dirty()
    
    def rotate(self, rotation: Quaternion):
        """Apply rotation"""
        self.rotation = self.rotation * rotation
        self.rotation.normalize()
        self._mark_dirty()
    
    def rotate_around_axis(self, axis: Vector3, angle: float):
        """Rotate around an axis by the given angle (in radians)"""
        rotation = Quaternion.from_axis_angle(axis, angle)
        self.rotate(rotation)
    
    def look_at(self, target: Vector3, up: Vector3 = None):
        """Orient transform to look at target position"""
        if up is None:
            up = Vector3.up()
        
        direction = (target - self.position).normalized()
        if direction.magnitude() == 0:
            return
        
        # Calculate rotation quaternion to look at target
        forward = Vector3.forward()
        if abs(direction.dot(forward)) > 0.9999:
            # Target is directly forward or backward
            if direction.dot(forward) > 0:
                self.rotation = Quaternion.identity()
            else:
                self.rotation = Quaternion.from_axis_angle(Vector3.up(), 3.14159)
        else:
            cross = forward.cross(direction).normalized()
            dot = forward.dot(direction)
            angle = math.acos(max(-1, min(1, dot)))
            self.rotation = Quaternion.from_axis_angle(cross, angle)
        
        self._mark_dirty()
    
    def get_forward(self) -> Vector3:
        """Get the forward direction vector"""
        return self.rotation * Vector3.forward()
    
    def get_up(self) -> Vector3:
        """Get the up direction vector"""
        return self.rotation * Vector3.up()
    
    def get_right(self) -> Vector3:
        """Get the right direction vector"""
        return self.rotation * Vector3.right()
    
    def get_matrix(self) -> Matrix4:
        """Get the transformation matrix"""
        if self._matrix_dirty or self._cached_matrix is None:
            # Build transformation matrix: T * R * S
            translation_matrix = Matrix4.translation(self.position)
            rotation_matrix = self.rotation.to_matrix()
            scale_matrix = Matrix4.scale(self.scale)
            
            self._cached_matrix = translation_matrix * rotation_matrix * scale_matrix
            self._matrix_dirty = False
        
        return self._cached_matrix
    
    def get_inverse_matrix(self) -> Matrix4:
        """Get the inverse transformation matrix"""
        return self.get_matrix().inverse()
    
    def transform_point(self, point: Vector3) -> Vector3:
        """Transform a point by this transform"""
        return self.get_matrix() * point
    
    def transform_direction(self, direction: Vector3) -> Vector3:
        """Transform a direction vector (no translation)"""
        return self.rotation * direction
    
    def _mark_dirty(self):
        """Mark the transformation matrix as dirty"""
        self._matrix_dirty = True
    
    def copy(self):
        """Create a copy of this transform"""
        return Transform(
            Vector3(self.position.x, self.position.y, self.position.z),
            Quaternion(self.rotation.x, self.rotation.y, self.rotation.z, self.rotation.w),
            Vector3(self.scale.x, self.scale.y, self.scale.z)
        )
