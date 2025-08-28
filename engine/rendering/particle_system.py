"""
GPU-accelerated particle system using compute shaders
"""

import numpy as np
from OpenGL.GL import *
from typing import Optional

from ..core.component import Component
from .compute_shader import ComputeShader, GPUBuffer
from .shader import Shader
from ..math.vector3 import Vector3
from ..utils.logger import Logger

class ParticleSystem(Component):
    """GPU-accelerated particle system component"""
    
    def __init__(self, max_particles: int = 10000):
        super().__init__()
        self.max_particles = max_particles
        self.particles_buffer: Optional[GPUBuffer] = None
        self.compute_shader: Optional[ComputeShader] = None
        self.render_shader: Optional[Shader] = None
        self.vao = None
        self.vbo = None
        self.logger = Logger()
        
        # Particle properties
        self.emitter_position = Vector3(0, 0, 0)
        self.emit_rate = 100.0  # particles per second
        self.particle_life = 5.0
        self.gravity = 9.81
        self.wind_force = Vector3(0, 0, 0)
        
        # Initialize particle system
        self._initialize_particles()
        self._create_compute_shader()
        self._create_render_shader()
        self._setup_rendering()
    
    def _initialize_particles(self):
        """Initialize particle data on GPU"""
        # Create particle data array
        # Each particle: position(3) + life(1) + velocity(3) + size(1) + color(4) + acceleration(3) + padding(1)
        particle_data = np.zeros((self.max_particles, 16), dtype=np.float32)
        
        # Initialize some particles with random positions
        for i in range(min(1000, self.max_particles)):
            # Position
            particle_data[i, 0:3] = np.random.uniform(-5, 5, 3)
            # Life
            particle_data[i, 3] = np.random.uniform(1, self.particle_life)
            # Velocity
            particle_data[i, 4:7] = np.random.uniform(-2, 2, 3)
            # Size
            particle_data[i, 7] = np.random.uniform(0.1, 0.3)
            # Color (RGBA)
            particle_data[i, 8:12] = [1.0, 0.5, 0.2, 1.0]
            # Acceleration
            particle_data[i, 12:15] = [0, 0, 0]
        
        # Create GPU buffer
        self.particles_buffer = GPUBuffer(particle_data, 0, GL_DYNAMIC_DRAW)
        self.logger.info(f"Initialized {self.max_particles} particles on GPU")
    
    def _create_compute_shader(self):
        """Create compute shader for particle updates"""
        compute_source = self._load_shader_file("shaders/compute/particle_update.glsl")
        if compute_source:
            self.compute_shader = ComputeShader(compute_source)
    
    def _create_render_shader(self):
        """Create rendering shader for particles"""
        vertex_source = """
        #version 330 core
        
        layout (location = 0) in vec3 aPos;
        layout (location = 1) in float aLife;
        layout (location = 2) in vec3 aVelocity;
        layout (location = 3) in float aSize;
        layout (location = 4) in vec4 aColor;
        
        uniform mat4 u_view;
        uniform mat4 u_projection;
        
        out vec4 ParticleColor;
        out float ParticleSize;
        
        void main() {
            if (aLife > 0.0) {
                gl_Position = u_projection * u_view * vec4(aPos, 1.0);
                gl_PointSize = aSize * 100.0; // Scale for visibility
                ParticleColor = aColor;
                ParticleSize = aSize;
            } else {
                gl_Position = vec4(0, 0, -1000, 1); // Hide dead particles
                gl_PointSize = 0.0;
                ParticleColor = vec4(0);
                ParticleSize = 0.0;
            }
        }
        """
        
        fragment_source = """
        #version 330 core
        
        in vec4 ParticleColor;
        in float ParticleSize;
        
        out vec4 FragColor;
        
        void main() {
            // Create circular particle
            vec2 coord = gl_PointCoord - vec2(0.5);
            float dist = length(coord);
            
            if (dist > 0.5) {
                discard;
            }
            
            // Soft edges
            float alpha = 1.0 - smoothstep(0.3, 0.5, dist);
            FragColor = vec4(ParticleColor.rgb, ParticleColor.a * alpha);
        }
        """
        
        self.render_shader = Shader(vertex_source, fragment_source)
    
    def _setup_rendering(self):
        """Setup VAO/VBO for particle rendering"""
        self.vao = glGenVertexArrays(1)
        self.vbo = glGenBuffers(1)
        
        glBindVertexArray(self.vao)
        glBindBuffer(GL_ARRAY_BUFFER, self.vbo)
        
        # Allocate buffer for particle rendering data
        glBufferData(GL_ARRAY_BUFFER, self.max_particles * 16 * 4, None, GL_DYNAMIC_DRAW)
        
        # Setup vertex attributes
        stride = 16 * 4  # 16 floats per particle
        
        # Position
        glVertexAttribPointer(0, 3, GL_FLOAT, GL_FALSE, stride, ctypes.c_void_p(0))
        glEnableVertexAttribArray(0)
        
        # Life
        glVertexAttribPointer(1, 1, GL_FLOAT, GL_FALSE, stride, ctypes.c_void_p(12))
        glEnableVertexAttribArray(1)
        
        # Velocity
        glVertexAttribPointer(2, 3, GL_FLOAT, GL_FALSE, stride, ctypes.c_void_p(16))
        glEnableVertexAttribArray(2)
        
        # Size
        glVertexAttribPointer(3, 1, GL_FLOAT, GL_FALSE, stride, ctypes.c_void_p(28))
        glEnableVertexAttribArray(3)
        
        # Color
        glVertexAttribPointer(4, 4, GL_FLOAT, GL_FALSE, stride, ctypes.c_void_p(32))
        glEnableVertexAttribArray(4)
        
        glBindBuffer(GL_ARRAY_BUFFER, 0)
        glBindVertexArray(0)
    
    def update(self, delta_time: float):
        """Update particles using compute shader"""
        if not self.compute_shader or not self.particles_buffer:
            return
        
        # Update emitter position from transform
        if self.game_object and hasattr(self.game_object, 'transform'):
            pos = self.game_object.transform.position
            self.emitter_position = Vector3(pos.x, pos.y, pos.z)
        
        # Use compute shader to update particles
        self.compute_shader.use()
        
        # Set uniforms
        self.compute_shader.set_uniform_float("u_delta_time", delta_time)
        self.compute_shader.set_uniform_float("u_gravity", self.gravity)
        self.compute_shader.set_uniform_vec3("u_wind_force", self.wind_force.to_array())
        self.compute_shader.set_uniform_float("u_max_life", self.particle_life)
        self.compute_shader.set_uniform_vec3("u_emitter_position", self.emitter_position.to_array())
        self.compute_shader.set_uniform_float("u_emit_rate", self.emit_rate)
        self.compute_shader.set_uniform_int("u_particle_count", self.max_particles)
        
        # Dispatch compute shader
        work_groups = (self.max_particles + 255) // 256  # Round up division
        self.compute_shader.dispatch(work_groups)
    
    def render(self, view_matrix: np.ndarray, projection_matrix: np.ndarray):
        """Render particles"""
        if not self.render_shader or not self.particles_buffer or not self.vao:
            return
        
        # Enable blending for particles
        glEnable(GL_BLEND)
        glBlendFunc(GL_SRC_ALPHA, GL_ONE_MINUS_SRC_ALPHA)
        glEnable(GL_PROGRAM_POINT_SIZE)
        
        # Use render shader
        self.render_shader.use()
        self.render_shader.set_uniform_matrix4("u_view", view_matrix)
        self.render_shader.set_uniform_matrix4("u_projection", projection_matrix)
        
        # Copy particle data from compute buffer to render buffer
        particle_data = self.particles_buffer.read_data()
        particle_data = particle_data.reshape(self.max_particles, 16)
        
        # Update VBO with particle data
        glBindBuffer(GL_ARRAY_BUFFER, self.vbo)
        glBufferSubData(GL_ARRAY_BUFFER, 0, particle_data.nbytes, particle_data)
        
        # Render particles as points
        glBindVertexArray(self.vao)
        glDrawArrays(GL_POINTS, 0, self.max_particles)
        glBindVertexArray(0)
        
        # Restore state
        glDisable(GL_PROGRAM_POINT_SIZE)
        glDisable(GL_BLEND)
    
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
        if self.particles_buffer:
            self.particles_buffer.cleanup()
        if self.compute_shader:
            self.compute_shader.cleanup()
        if self.render_shader:
            self.render_shader.cleanup()
        if self.vao:
            glDeleteVertexArrays(1, [self.vao])
        if self.vbo:
            glDeleteBuffers(1, [self.vbo])