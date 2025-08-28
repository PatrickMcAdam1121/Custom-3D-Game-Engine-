"""
Shader system for OpenGL programs
"""

from OpenGL.GL import *
import numpy as np
from typing import Dict, Any

from ..utils.logger import Logger

class Shader:
    """Shader program wrapper for OpenGL"""
    
    def __init__(self, vertex_source: str, fragment_source: str):
        self.program_id = None
        self.uniforms: Dict[str, int] = {}
        self.logger = Logger()
        
        # Compile and link shaders
        vertex_shader = self._compile_shader(vertex_source, GL_VERTEX_SHADER)
        fragment_shader = self._compile_shader(fragment_source, GL_FRAGMENT_SHADER)
        
        if vertex_shader and fragment_shader:
            self.program_id = self._link_program(vertex_shader, fragment_shader)
            
            # Clean up shader objects
            glDeleteShader(vertex_shader)
            glDeleteShader(fragment_shader)
        
        if self.program_id:
            self.logger.info("Shader compiled successfully")
        else:
            self.logger.error("Failed to compile shader")
    
    def _compile_shader(self, source: str, shader_type: int) -> int:
        """Compile a shader from source code"""
        shader = glCreateShader(shader_type)
        glShaderSource(shader, source)
        glCompileShader(shader)
        
        # Check compilation status
        if not glGetShaderiv(shader, GL_COMPILE_STATUS):
            error = glGetShaderInfoLog(shader).decode()
            shader_type_name = "vertex" if shader_type == GL_VERTEX_SHADER else "fragment"
            self.logger.error(f"Failed to compile {shader_type_name} shader: {error}")
            glDeleteShader(shader)
            return 0
        
        return shader
    
    def _link_program(self, vertex_shader: int, fragment_shader: int) -> int:
        """Link shaders into a program"""
        program = glCreateProgram()
        glAttachShader(program, vertex_shader)
        glAttachShader(program, fragment_shader)
        glLinkProgram(program)
        
        # Check linking status
        if not glGetProgramiv(program, GL_LINK_STATUS):
            error = glGetProgramInfoLog(program).decode()
            self.logger.error(f"Failed to link shader program: {error}")
            glDeleteProgram(program)
            return 0
        
        return program
    
    def use(self):
        """Use this shader program"""
        if self.program_id:
            glUseProgram(self.program_id)
    
    def _get_uniform_location(self, name: str) -> int:
        """Get uniform location, caching results"""
        if name not in self.uniforms:
            if self.program_id:
                location = glGetUniformLocation(self.program_id, name)
                self.uniforms[name] = location
                if location == -1:
                    self.logger.warning(f"Uniform '{name}' not found in shader")
            else:
                return -1
        
        return self.uniforms[name]
    
    def set_bool(self, name: str, value: bool):
        """Set boolean uniform"""
        location = self._get_uniform_location(name)
        if location != -1:
            glUniform1i(location, int(value))
    
    def set_int(self, name: str, value: int):
        """Set integer uniform"""
        location = self._get_uniform_location(name)
        if location != -1:
            glUniform1i(location, value)
    
    def set_float(self, name: str, value: float):
        """Set float uniform"""
        location = self._get_uniform_location(name)
        if location != -1:
            glUniform1f(location, value)
    
    def set_vector2(self, name: str, value: list):
        """Set vec2 uniform"""
        location = self._get_uniform_location(name)
        if location != -1:
            glUniform2f(location, value[0], value[1])
    
    def set_vector3(self, name: str, value: list):
        """Set vec3 uniform"""
        location = self._get_uniform_location(name)
        if location != -1:
            glUniform3f(location, value[0], value[1], value[2])
    
    def set_vector4(self, name: str, value: list):
        """Set vec4 uniform"""
        location = self._get_uniform_location(name)
        if location != -1:
            glUniform4f(location, value[0], value[1], value[2], value[3])
    
    def set_matrix4(self, name: str, matrix: np.ndarray):
        """Set mat4 uniform"""
        location = self._get_uniform_location(name)
        if location != -1:
            glUniformMatrix4fv(location, 1, GL_FALSE, matrix.flatten())
    
    def cleanup(self):
        """Clean up OpenGL resources"""
        if self.program_id:
            glDeleteProgram(self.program_id)
            self.program_id = None
    
    @staticmethod
    def load_from_file(vertex_path: str, fragment_path: str):
        """Load shader from files"""
        try:
            with open(vertex_path, 'r') as f:
                vertex_source = f.read()
            with open(fragment_path, 'r') as f:
                fragment_source = f.read()
            
            return Shader(vertex_source, fragment_source)
        except IOError as e:
            Logger().error(f"Failed to load shader files: {e}")
            return None
