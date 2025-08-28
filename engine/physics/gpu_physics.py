"""
GPU-accelerated physics system using compute shaders
"""

import numpy as np
from OpenGL.GL import *
from typing import List, Optional

from ..core.component import Component
from ..rendering.compute_shader import ComputeShader, GPUBuffer
from ..math.vector3 import Vector3
from ..utils.logger import Logger

class GPUPhysicsObject:
    """Physics object for GPU computation"""
    
    def __init__(self, position: Vector3, mass: float = 1.0, radius: float = 0.5):
        self.position = position
        self.velocity = Vector3(0, 0, 0)
        self.acceleration = Vector3(0, 0, 0)
        self.mass = mass
        self.radius = radius
        self.restitution = 0.8  # Bounce factor
        self.enabled = True

class GPUPhysicsWorld(Component):
    """GPU-accelerated physics world using compute shaders"""
    
    def __init__(self, max_objects: int = 1000):
        super().__init__()
        self.max_objects = max_objects
        self.physics_objects: List[GPUPhysicsObject] = []
        self.physics_buffer: Optional[GPUBuffer] = None
        self.collision_buffer: Optional[GPUBuffer] = None
        self.compute_shader: Optional[ComputeShader] = None
        self.logger = Logger()
        
        # Physics settings
        self.gravity = Vector3(0, -9.81, 0)
        self.damping = 0.01
        self.world_bounds_min = Vector3(-50, -10, -50)
        self.world_bounds_max = Vector3(50, 50, 50)
        
        # Initialize GPU physics
        self._initialize_gpu_physics()
    
    def _initialize_gpu_physics(self):
        """Initialize GPU physics system"""
        # Create physics data array
        # Each object: position(3) + mass(1) + velocity(3) + restitution(1) + acceleration(3) + radius(1) + bounds(4)
        physics_data = np.zeros((self.max_objects, 16), dtype=np.float32)
        
        # Create collision pairs buffer
        collision_data = np.zeros(self.max_objects * self.max_objects, dtype=np.int32)
        
        # Create GPU buffers
        self.physics_buffer = GPUBuffer(physics_data, 0, GL_DYNAMIC_DRAW)
        self.collision_buffer = GPUBuffer(collision_data, 1, GL_DYNAMIC_DRAW)
        
        # Create compute shader
        self._create_compute_shader()
        
        self.logger.info(f"GPU Physics initialized with {self.max_objects} max objects")
    
    def _create_compute_shader(self):
        """Create compute shader for physics updates"""
        compute_source = self._load_shader_file("shaders/compute/physics_update.glsl")
        if compute_source:
            self.compute_shader = ComputeShader(compute_source)
    
    def add_object(self, physics_object: GPUPhysicsObject) -> int:
        """Add physics object and return its index"""
        if len(self.physics_objects) >= self.max_objects:
            self.logger.warning("Max physics objects reached")
            return -1
        
        self.physics_objects.append(physics_object)
        index = len(self.physics_objects) - 1
        
        # Update GPU buffer
        self._update_object_on_gpu(index, physics_object)
        
        return index
    
    def _update_object_on_gpu(self, index: int, obj: GPUPhysicsObject):
        """Update single object data on GPU"""
        if not self.physics_buffer or index >= self.max_objects:
            return
        
        # Prepare object data
        object_data = np.array([
            obj.position.x, obj.position.y, obj.position.z, obj.mass,
            obj.velocity.x, obj.velocity.y, obj.velocity.z, obj.restitution,
            obj.acceleration.x, obj.acceleration.y, obj.acceleration.z, obj.radius,
            obj.position.x - obj.radius, obj.position.y - obj.radius,  # AABB min
            obj.position.x + obj.radius, obj.position.y + obj.radius   # AABB max
        ], dtype=np.float32)
        
        # Update GPU buffer
        offset = index * 16 * 4  # 16 floats per object, 4 bytes per float
        self.physics_buffer.update_data(object_data, offset)
    
    def update(self, delta_time: float):
        """Update physics using GPU compute shader"""
        if not self.compute_shader or not self.physics_buffer or len(self.physics_objects) == 0:
            return
        
        # Use compute shader to update physics
        self.compute_shader.use()
        
        # Set uniforms
        self.compute_shader.set_uniform_float("u_delta_time", delta_time)
        self.compute_shader.set_uniform_vec3("u_gravity", self.gravity.to_array())
        self.compute_shader.set_uniform_float("u_damping", self.damping)
        self.compute_shader.set_uniform_int("u_object_count", len(self.physics_objects))
        self.compute_shader.set_uniform_vec3("u_world_bounds_min", self.world_bounds_min.to_array())
        self.compute_shader.set_uniform_vec3("u_world_bounds_max", self.world_bounds_max.to_array())
        
        # Dispatch compute shader
        work_groups = (len(self.physics_objects) + 63) // 64  # Round up division
        self.compute_shader.dispatch(work_groups)
        
        # Read back physics data and update objects
        self._read_back_physics_data()
    
    def _read_back_physics_data(self):
        """Read physics data back from GPU and update objects"""
        if not self.physics_buffer:
            return
        
        # Read data from GPU
        physics_data = self.physics_buffer.read_data()
        physics_data = physics_data.reshape(self.max_objects, 16)
        
        # Update physics objects
        for i, obj in enumerate(self.physics_objects):
            if i >= self.max_objects:
                break
            
            data = physics_data[i]
            obj.position = Vector3(data[0], data[1], data[2])
            obj.velocity = Vector3(data[4], data[5], data[6])
            obj.acceleration = Vector3(data[8], data[9], data[10])
    
    def get_object_position(self, index: int) -> Vector3:
        """Get position of physics object"""
        if 0 <= index < len(self.physics_objects):
            return self.physics_objects[index].position
        return Vector3(0, 0, 0)
    
    def set_object_position(self, index: int, position: Vector3):
        """Set position of physics object"""
        if 0 <= index < len(self.physics_objects):
            self.physics_objects[index].position = position
            self._update_object_on_gpu(index, self.physics_objects[index])
    
    def apply_force(self, index: int, force: Vector3):
        """Apply force to physics object"""
        if 0 <= index < len(self.physics_objects):
            obj = self.physics_objects[index]
            acceleration = force / obj.mass
            obj.acceleration = obj.acceleration + acceleration
            self._update_object_on_gpu(index, obj)
    
    def _load_shader_file(self, filename: str) -> Optional[str]:
        """Load shader source from file"""
        try:
            with open(filename, 'r') as f:
                return f.read()
        except FileNotFoundError:
            self.logger.error(f"Shader file not found: {filename}")
            return None
    
    def cleanup(self):
        """Clean up OpenGL resources"""
        if self.physics_buffer:
            self.physics_buffer.cleanup()
        if self.collision_buffer:
            self.collision_buffer.cleanup()
        if self.compute_shader:
            self.compute_shader.cleanup()