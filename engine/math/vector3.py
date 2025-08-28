"""
3D Vector mathematics
"""

import math
import numpy as np

class Vector3:
    """3D Vector class with common vector operations"""
    
    def __init__(self, x: float = 0.0, y: float = 0.0, z: float = 0.0):
        self.x = float(x)
        self.y = float(y)
        self.z = float(z)
    
    def __str__(self):
        return f"Vector3({self.x:.3f}, {self.y:.3f}, {self.z:.3f})"
    
    def __repr__(self):
        return self.__str__()
    
    def __add__(self, other):
        if isinstance(other, Vector3):
            return Vector3(self.x + other.x, self.y + other.y, self.z + other.z)
        return Vector3(self.x + other, self.y + other, self.z + other)
    
    def __sub__(self, other):
        if isinstance(other, Vector3):
            return Vector3(self.x - other.x, self.y - other.y, self.z - other.z)
        return Vector3(self.x - other, self.y - other, self.z - other)
    
    def __mul__(self, scalar):
        return Vector3(self.x * scalar, self.y * scalar, self.z * scalar)
    
    def __rmul__(self, scalar):
        return self.__mul__(scalar)
    
    def __truediv__(self, scalar):
        return Vector3(self.x / scalar, self.y / scalar, self.z / scalar)
    
    def __eq__(self, other):
        if not isinstance(other, Vector3):
            return False
        return abs(self.x - other.x) < 1e-6 and abs(self.y - other.y) < 1e-6 and abs(self.z - other.z) < 1e-6
    
    def magnitude(self):
        """Calculate the magnitude (length) of the vector"""
        return math.sqrt(self.x * self.x + self.y * self.y + self.z * self.z)
    
    def magnitude_squared(self):
        """Calculate the squared magnitude of the vector"""
        return self.x * self.x + self.y * self.y + self.z * self.z
    
    def normalized(self):
        """Return a normalized copy of this vector"""
        mag = self.magnitude()
        if mag == 0:
            return Vector3(0, 0, 0)
        return Vector3(self.x / mag, self.y / mag, self.z / mag)
    
    def normalize(self):
        """Normalize this vector in place"""
        mag = self.magnitude()
        if mag > 0:
            self.x /= mag
            self.y /= mag
            self.z /= mag
    
    def dot(self, other):
        """Calculate dot product with another vector"""
        return self.x * other.x + self.y * other.y + self.z * other.z
    
    def cross(self, other):
        """Calculate cross product with another vector"""
        return Vector3(
            self.y * other.z - self.z * other.y,
            self.z * other.x - self.x * other.z,
            self.x * other.y - self.y * other.x
        )
    
    def distance(self, other):
        """Calculate distance to another vector"""
        return (self - other).magnitude()
    
    def lerp(self, other, t):
        """Linear interpolation between this vector and another"""
        t = max(0, min(1, t))  # Clamp t between 0 and 1
        return self + (other - self) * t
    
    def to_array(self):
        """Convert to numpy array"""
        return np.array([self.x, self.y, self.z], dtype=np.float32)
    
    @staticmethod
    def zero():
        """Return zero vector"""
        return Vector3(0, 0, 0)
    
    @staticmethod
    def one():
        """Return vector with all components set to 1"""
        return Vector3(1, 1, 1)
    
    @staticmethod
    def up():
        """Return up vector (0, 1, 0)"""
        return Vector3(0, 1, 0)
    
    @staticmethod
    def down():
        """Return down vector (0, -1, 0)"""
        return Vector3(0, -1, 0)
    
    @staticmethod
    def left():
        """Return left vector (-1, 0, 0)"""
        return Vector3(-1, 0, 0)
    
    @staticmethod
    def right():
        """Return right vector (1, 0, 0)"""
        return Vector3(1, 0, 0)
    
    @staticmethod
    def forward():
        """Return forward vector (0, 0, -1)"""
        return Vector3(0, 0, -1)
    
    @staticmethod
    def back():
        """Return back vector (0, 0, 1)"""
        return Vector3(0, 0, 1)
