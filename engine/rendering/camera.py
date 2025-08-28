"""
Camera component for rendering
"""

import math
from ..core.component import Component
from ..math.vector3 import Vector3
from ..math.matrix4 import Matrix4

class Camera(Component):
    """Camera component for rendering scenes"""
    
    def __init__(self, fov=60.0, near=0.1, far=1000.0, aspect_ratio=None):
        super().__init__()
        self.field_of_view = math.radians(fov)  # Convert to radians
        self.near_plane = near
        self.far_plane = far
        self.aspect_ratio = aspect_ratio if aspect_ratio else 16.0/9.0
        self.is_main = True  # Mark as main camera by default
        
        # Camera movement parameters
        self.movement_speed = 5.0
        self.rotation_speed = 2.0
        self.mouse_sensitivity = 0.002
        
        # Cached matrices
        self._view_matrix_dirty = True
        self._projection_matrix_dirty = True
        self._cached_view_matrix = None
        self._cached_projection_matrix = None
    
    def get_view_matrix(self) -> Matrix4:
        """Get the view matrix for this camera"""
        if self._view_matrix_dirty or self._cached_view_matrix is None:
            position = self.game_object.transform.position
            forward = self.game_object.transform.get_forward()
            up = self.game_object.transform.get_up()
            target = position + forward
            
            self._cached_view_matrix = Matrix4.look_at(position, target, up)
            self._view_matrix_dirty = False
        
        return self._cached_view_matrix
    
    def get_projection_matrix(self) -> Matrix4:
        """Get the projection matrix for this camera"""
        if self._projection_matrix_dirty or self._cached_projection_matrix is None:
            self._cached_projection_matrix = Matrix4.perspective(
                self.field_of_view, self.aspect_ratio, self.near_plane, self.far_plane
            )
            self._projection_matrix_dirty = False
        
        return self._cached_projection_matrix
    
    def set_aspect_ratio(self, aspect_ratio: float):
        """Set the aspect ratio and mark projection matrix as dirty"""
        self.aspect_ratio = aspect_ratio
        self._projection_matrix_dirty = True
    
    def move_forward(self, distance: float):
        """Move camera forward"""
        forward = self.game_object.transform.get_forward()
        self.game_object.transform.translate(forward * distance)
        self._view_matrix_dirty = True
    
    def move_backward(self, distance: float):
        """Move camera backward"""
        self.move_forward(-distance)
    
    def move_right(self, distance: float):
        """Move camera right"""
        right = self.game_object.transform.get_right()
        self.game_object.transform.translate(right * distance)
        self._view_matrix_dirty = True
    
    def move_left(self, distance: float):
        """Move camera left"""
        self.move_right(-distance)
    
    def move_up(self, distance: float):
        """Move camera up"""
        up = self.game_object.transform.get_up()
        self.game_object.transform.translate(up * distance)
        self._view_matrix_dirty = True
    
    def move_down(self, distance: float):
        """Move camera down"""
        self.move_up(-distance)
    
    def rotate_yaw(self, angle: float):
        """Rotate camera around Y axis (yaw)"""
        self.game_object.transform.rotate_around_axis(Vector3.up(), angle)
        self._view_matrix_dirty = True
    
    def rotate_pitch(self, angle: float):
        """Rotate camera around X axis (pitch)"""
        right = self.game_object.transform.get_right()
        self.game_object.transform.rotate_around_axis(right, angle)
        self._view_matrix_dirty = True
    
    def screen_to_world_ray(self, screen_x: float, screen_y: float, screen_width: int, screen_height: int):
        """Convert screen coordinates to world ray"""
        # Normalize screen coordinates to [-1, 1]
        ndc_x = (2.0 * screen_x) / screen_width - 1.0
        ndc_y = 1.0 - (2.0 * screen_y) / screen_height
        
        # Convert to camera space
        proj_matrix = self.get_projection_matrix()
        view_matrix = self.get_view_matrix()
        
        # Calculate ray direction
        inv_proj = proj_matrix.inverse()
        inv_view = view_matrix.inverse()
        
        # Ray in camera space
        ray_clip = Vector3(ndc_x, ndc_y, -1.0)
        
        # Transform to world space
        ray_world = inv_view * (inv_proj * ray_clip)
        ray_direction = (ray_world - self.game_object.transform.position).normalized()
        
        return {
            'origin': self.game_object.transform.position,
            'direction': ray_direction
        }
    
    def update(self, delta_time: float):
        """Update camera component"""
        # Mark matrices as dirty if transform changed
        # This could be optimized by listening to transform changes
        pass
