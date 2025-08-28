"""
4x4 Matrix mathematics for 3D transformations
"""

import math
import numpy as np
from .vector3 import Vector3

class Matrix4:
    """4x4 Matrix class for 3D transformations"""
    
    def __init__(self, data=None):
        if data is None:
            self.data = np.eye(4, dtype=np.float32)
        else:
            self.data = np.array(data, dtype=np.float32)
    
    def __str__(self):
        return str(self.data)
    
    def __mul__(self, other):
        if isinstance(other, Matrix4):
            return Matrix4(np.dot(self.data, other.data))
        elif isinstance(other, Vector3):
            # Transform vector by matrix
            vec4 = np.array([other.x, other.y, other.z, 1.0])
            result = np.dot(self.data, vec4)
            return Vector3(result[0], result[1], result[2])
        else:
            return Matrix4(self.data * other)
    
    def __rmul__(self, other):
        return Matrix4(other * self.data)
    
    def transpose(self):
        """Return transposed matrix"""
        return Matrix4(self.data.T)
    
    def inverse(self):
        """Return inverse matrix"""
        return Matrix4(np.linalg.inv(self.data))
    
    def determinant(self):
        """Calculate determinant"""
        return np.linalg.det(self.data)
    
    @staticmethod
    def identity():
        """Create identity matrix"""
        return Matrix4()
    
    @staticmethod
    def translation(position: Vector3):
        """Create translation matrix"""
        matrix = Matrix4()
        matrix.data[0, 3] = position.x
        matrix.data[1, 3] = position.y
        matrix.data[2, 3] = position.z
        return matrix
    
    @staticmethod
    def scale(scale: Vector3):
        """Create scale matrix"""
        matrix = Matrix4()
        matrix.data[0, 0] = scale.x
        matrix.data[1, 1] = scale.y
        matrix.data[2, 2] = scale.z
        return matrix
    
    @staticmethod
    def rotation_x(angle: float):
        """Create rotation matrix around X axis (angle in radians)"""
        cos_a = math.cos(angle)
        sin_a = math.sin(angle)
        matrix = Matrix4()
        matrix.data[1, 1] = cos_a
        matrix.data[1, 2] = -sin_a
        matrix.data[2, 1] = sin_a
        matrix.data[2, 2] = cos_a
        return matrix
    
    @staticmethod
    def rotation_y(angle: float):
        """Create rotation matrix around Y axis (angle in radians)"""
        cos_a = math.cos(angle)
        sin_a = math.sin(angle)
        matrix = Matrix4()
        matrix.data[0, 0] = cos_a
        matrix.data[0, 2] = sin_a
        matrix.data[2, 0] = -sin_a
        matrix.data[2, 2] = cos_a
        return matrix
    
    @staticmethod
    def rotation_z(angle: float):
        """Create rotation matrix around Z axis (angle in radians)"""
        cos_a = math.cos(angle)
        sin_a = math.sin(angle)
        matrix = Matrix4()
        matrix.data[0, 0] = cos_a
        matrix.data[0, 1] = -sin_a
        matrix.data[1, 0] = sin_a
        matrix.data[1, 1] = cos_a
        return matrix
    
    @staticmethod
    def perspective(fov: float, aspect: float, near: float, far: float):
        """Create perspective projection matrix"""
        matrix = Matrix4(np.zeros((4, 4)))
        
        tan_half_fov = math.tan(fov / 2.0)
        
        matrix.data[0, 0] = 1.0 / (aspect * tan_half_fov)
        matrix.data[1, 1] = 1.0 / tan_half_fov
        matrix.data[2, 2] = -(far + near) / (far - near)
        matrix.data[2, 3] = -(2.0 * far * near) / (far - near)
        matrix.data[3, 2] = -1.0
        
        return matrix
    
    @staticmethod
    def look_at(eye: Vector3, target: Vector3, up: Vector3):
        """Create look-at view matrix"""
        forward = (target - eye).normalized()
        right = forward.cross(up).normalized()
        up_new = right.cross(forward)
        
        matrix = Matrix4()
        
        # Set rotation part
        matrix.data[0, 0] = right.x
        matrix.data[1, 0] = right.y
        matrix.data[2, 0] = right.z
        
        matrix.data[0, 1] = up_new.x
        matrix.data[1, 1] = up_new.y
        matrix.data[2, 1] = up_new.z
        
        matrix.data[0, 2] = -forward.x
        matrix.data[1, 2] = -forward.y
        matrix.data[2, 2] = -forward.z
        
        # Set translation part
        matrix.data[0, 3] = -right.dot(eye)
        matrix.data[1, 3] = -up_new.dot(eye)
        matrix.data[2, 3] = forward.dot(eye)
        
        return matrix
