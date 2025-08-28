"""
Quaternion class for 3D rotations
"""

import math
import numpy as np
from .vector3 import Vector3
from .matrix4 import Matrix4

class Quaternion:
    """Quaternion class for representing 3D rotations"""
    
    def __init__(self, x: float = 0.0, y: float = 0.0, z: float = 0.0, w: float = 1.0):
        self.x = float(x)
        self.y = float(y)
        self.z = float(z)
        self.w = float(w)
    
    def __str__(self):
        return f"Quaternion({self.x:.3f}, {self.y:.3f}, {self.z:.3f}, {self.w:.3f})"
    
    def __repr__(self):
        return self.__str__()
    
    def __mul__(self, other):
        if isinstance(other, Quaternion):
            # Quaternion multiplication
            return Quaternion(
                self.w * other.x + self.x * other.w + self.y * other.z - self.z * other.y,
                self.w * other.y - self.x * other.z + self.y * other.w + self.z * other.x,
                self.w * other.z + self.x * other.y - self.y * other.x + self.z * other.w,
                self.w * other.w - self.x * other.x - self.y * other.y - self.z * other.z
            )
        elif isinstance(other, Vector3):
            # Rotate vector by quaternion
            return self.rotate_vector(other)
        else:
            # Scalar multiplication
            return Quaternion(self.x * other, self.y * other, self.z * other, self.w * other)
    
    def magnitude(self):
        """Calculate the magnitude of the quaternion"""
        return math.sqrt(self.x * self.x + self.y * self.y + self.z * self.z + self.w * self.w)
    
    def normalized(self):
        """Return a normalized copy of this quaternion"""
        mag = self.magnitude()
        if mag == 0:
            return Quaternion()
        return Quaternion(self.x / mag, self.y / mag, self.z / mag, self.w / mag)
    
    def normalize(self):
        """Normalize this quaternion in place"""
        mag = self.magnitude()
        if mag > 0:
            self.x /= mag
            self.y /= mag
            self.z /= mag
            self.w /= mag
    
    def conjugate(self):
        """Return the conjugate of this quaternion"""
        return Quaternion(-self.x, -self.y, -self.z, self.w)
    
    def inverse(self):
        """Return the inverse of this quaternion"""
        conj = self.conjugate()
        mag_sq = self.x * self.x + self.y * self.y + self.z * self.z + self.w * self.w
        if mag_sq == 0:
            return Quaternion()
        return conj * (1.0 / mag_sq)
    
    def rotate_vector(self, vector: Vector3) -> Vector3:
        """Rotate a vector by this quaternion"""
        # Convert vector to quaternion
        vec_quat = Quaternion(vector.x, vector.y, vector.z, 0)
        
        # Apply rotation: q * v * q^-1
        result = self * vec_quat * self.conjugate()
        
        return Vector3(result.x, result.y, result.z)
    
    def to_matrix(self) -> Matrix4:
        """Convert quaternion to rotation matrix"""
        x, y, z, w = self.x, self.y, self.z, self.w
        
        # Normalize
        mag = self.magnitude()
        if mag > 0:
            x /= mag
            y /= mag
            z /= mag
            w /= mag
        
        matrix = Matrix4()
        
        # Calculate matrix elements
        xx, yy, zz = x * x, y * y, z * z
        xy, xz, yz = x * y, x * z, y * z
        wx, wy, wz = w * x, w * y, w * z
        
        matrix.data[0, 0] = 1 - 2 * (yy + zz)
        matrix.data[0, 1] = 2 * (xy - wz)
        matrix.data[0, 2] = 2 * (xz + wy)
        
        matrix.data[1, 0] = 2 * (xy + wz)
        matrix.data[1, 1] = 1 - 2 * (xx + zz)
        matrix.data[1, 2] = 2 * (yz - wx)
        
        matrix.data[2, 0] = 2 * (xz - wy)
        matrix.data[2, 1] = 2 * (yz + wx)
        matrix.data[2, 2] = 1 - 2 * (xx + yy)
        
        return matrix
    
    def to_euler_angles(self) -> Vector3:
        """Convert quaternion to Euler angles (in radians)"""
        # Roll (x-axis rotation)
        sinr_cosp = 2 * (self.w * self.x + self.y * self.z)
        cosr_cosp = 1 - 2 * (self.x * self.x + self.y * self.y)
        roll = math.atan2(sinr_cosp, cosr_cosp)
        
        # Pitch (y-axis rotation)
        sinp = 2 * (self.w * self.y - self.z * self.x)
        if abs(sinp) >= 1:
            pitch = math.copysign(math.pi / 2, sinp)  # Use 90 degrees if out of range
        else:
            pitch = math.asin(sinp)
        
        # Yaw (z-axis rotation)
        siny_cosp = 2 * (self.w * self.z + self.x * self.y)
        cosy_cosp = 1 - 2 * (self.y * self.y + self.z * self.z)
        yaw = math.atan2(siny_cosp, cosy_cosp)
        
        return Vector3(roll, pitch, yaw)
    
    @staticmethod
    def identity():
        """Return identity quaternion"""
        return Quaternion(0, 0, 0, 1)
    
    @staticmethod
    def from_axis_angle(axis: Vector3, angle: float):
        """Create quaternion from axis and angle (angle in radians)"""
        axis = axis.normalized()
        half_angle = angle * 0.5
        sin_half = math.sin(half_angle)
        cos_half = math.cos(half_angle)
        
        return Quaternion(
            axis.x * sin_half,
            axis.y * sin_half,
            axis.z * sin_half,
            cos_half
        )
    
    @staticmethod
    def from_euler_angles(x: float, y: float, z: float):
        """Create quaternion from Euler angles (in radians)"""
        cx = math.cos(x * 0.5)
        sx = math.sin(x * 0.5)
        cy = math.cos(y * 0.5)
        sy = math.sin(y * 0.5)
        cz = math.cos(z * 0.5)
        sz = math.sin(z * 0.5)
        
        return Quaternion(
            sx * cy * cz - cx * sy * sz,
            cx * sy * cz + sx * cy * sz,
            cx * cy * sz - sx * sy * cz,
            cx * cy * cz + sx * sy * sz
        )
    
    @staticmethod
    def slerp(q1, q2, t):
        """Spherical linear interpolation between two quaternions"""
        dot = q1.x * q2.x + q1.y * q2.y + q1.z * q2.z + q1.w * q2.w
        
        # If the dot product is negative, the quaternions have opposite handedness
        # and slerp won't take the shorter path. Fix by reversing one quaternion.
        if dot < 0.0:
            q2 = Quaternion(-q2.x, -q2.y, -q2.z, -q2.w)
            dot = -dot
        
        # If the inputs are too close for comfort, linearly interpolate
        if dot > 0.9995:
            result = Quaternion(
                q1.x + t * (q2.x - q1.x),
                q1.y + t * (q2.y - q1.y),
                q1.z + t * (q2.z - q1.z),
                q1.w + t * (q2.w - q1.w)
            )
            result.normalize()
            return result
        
        # Since dot is in range [0, 1], acos is safe
        theta_0 = math.acos(abs(dot))        # theta_0 = angle between input vectors
        theta = theta_0 * t                  # theta = angle between q1 and result
        sin_theta = math.sin(theta)          # compute this value only once
        sin_theta_0 = math.sin(theta_0)      # compute this value only once
        
        s0 = math.cos(theta) - dot * sin_theta / sin_theta_0  # == sin(theta_0 - theta) / sin(theta_0)
        s1 = sin_theta / sin_theta_0
        
        return Quaternion(
            s0 * q1.x + s1 * q2.x,
            s0 * q1.y + s1 * q2.y,
            s0 * q1.z + s1 * q2.z,
            s0 * q1.w + s1 * q2.w
        )
