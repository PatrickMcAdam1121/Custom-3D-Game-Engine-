"""
GPU Compute Shader system for advanced parallel processing
"""

from OpenGL.GL import *
import numpy as np
from typing import Dict, Any

from ..utils.logger import Logger

class ComputeShader:
    """GPU Compute Shader for parallel processing"""
    
    def __init__(self, compute_source: str):
        self.program_id = None
        self.uniforms: Dict[str, int] = {}
        self.logger = Logger()
        
        # Compile compute shader
        compute_shader = self._compile_shader(compute_source, GL_COMPUTE_SHADER)
        
        if compute_shader:
            self.program_id = self._link_program(compute_shader)
            glDeleteShader(compute_shader)
        
        if self.program_id:
            self.logger.info("Compute shader compiled successfully")
        else:
            self.logger.error("Failed to compile compute shader")
    
    def _compile_shader(self, source: str, shader_type: int) -> int:
        """Compile compute shader from source code"""
        shader = glCreateShader(shader_type)
        glShaderSource(shader, source)
        glCompileShader(shader)
        
        # Check compilation status
        if not glGetShaderiv(shader, GL_COMPILE_STATUS):
            error = glGetShaderInfoLog(shader).decode()
            self.logger.error(f"Failed to compile compute shader: {error}")
            glDeleteShader(shader)
            return 0
        
        return shader
    
    def _link_program(self, compute_shader: int) -> int:
        """Link compute shader into a program"""
        program = glCreateProgram()
        glAttachShader(program, compute_shader)
        glLinkProgram(program)
        
        # Check linking status
        if not glGetProgramiv(program, GL_LINK_STATUS):
            error = glGetProgramInfoLog(program).decode()
            self.logger.error(f"Failed to link compute program: {error}")
            glDeleteProgram(program)
            return 0
        
        return program
    
    def use(self):
        """Use this compute shader program"""
        if self.program_id:
            glUseProgram(self.program_id)
    
    def dispatch(self, x: int, y: int = 1, z: int = 1):
        """Dispatch compute shader with work groups"""
        if self.program_id:
            glDispatchCompute(x, y, z)
            glMemoryBarrier(GL_SHADER_STORAGE_BARRIER_BIT)
    
    def set_uniform_int(self, name: str, value: int):
        """Set integer uniform"""
        location = self._get_uniform_location(name)
        if location != -1:
            glUniform1i(location, value)
    
    def set_uniform_float(self, name: str, value: float):
        """Set float uniform"""
        location = self._get_uniform_location(name)
        if location != -1:
            glUniform1f(location, value)
    
    def set_uniform_vec3(self, name: str, value: np.ndarray):
        """Set vec3 uniform"""
        location = self._get_uniform_location(name)
        if location != -1:
            glUniform3fv(location, 1, value)
    
    def _get_uniform_location(self, name: str) -> int:
        """Get uniform location, caching results"""
        if name not in self.uniforms:
            if self.program_id:
                self.uniforms[name] = glGetUniformLocation(self.program_id, name)
            else:
                return -1
        return self.uniforms[name]
    
    def cleanup(self):
        """Clean up OpenGL resources"""
        if self.program_id:
            glDeleteProgram(self.program_id)
            self.program_id = None


class GPUBuffer:
    """GPU buffer for compute shader storage"""
    
    def __init__(self, data: np.ndarray, binding_point: int, access: int = GL_DYNAMIC_DRAW):
        self.buffer_id = None
        self.binding_point = binding_point
        self.size = data.nbytes
        
        # Create buffer
        self.buffer_id = glGenBuffers(1)
        glBindBuffer(GL_SHADER_STORAGE_BUFFER, self.buffer_id)
        glBufferData(GL_SHADER_STORAGE_BUFFER, data.nbytes, data, access)
        
        # Bind to shader storage buffer binding point
        glBindBufferBase(GL_SHADER_STORAGE_BUFFER, binding_point, self.buffer_id)
        glBindBuffer(GL_SHADER_STORAGE_BUFFER, 0)
    
    def update_data(self, data: np.ndarray, offset: int = 0):
        """Update buffer data"""
        if self.buffer_id:
            glBindBuffer(GL_SHADER_STORAGE_BUFFER, self.buffer_id)
            glBufferSubData(GL_SHADER_STORAGE_BUFFER, offset, data.nbytes, data)
            glBindBuffer(GL_SHADER_STORAGE_BUFFER, 0)
    
    def read_data(self, dtype=np.float32) -> np.ndarray:
        """Read data back from GPU"""
        if self.buffer_id:
            glBindBuffer(GL_SHADER_STORAGE_BUFFER, self.buffer_id)
            data = glGetBufferSubData(GL_SHADER_STORAGE_BUFFER, 0, self.size)
            glBindBuffer(GL_SHADER_STORAGE_BUFFER, 0)
            return np.frombuffer(data, dtype=dtype)
        return np.array([])
    
    def cleanup(self):
        """Clean up OpenGL resources"""
        if self.buffer_id:
            glDeleteBuffers(1, [self.buffer_id])
            self.buffer_id = None