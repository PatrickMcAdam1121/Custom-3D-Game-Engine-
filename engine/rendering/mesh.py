"""
Mesh and MeshRenderer components
"""

from OpenGL.GL import *
import numpy as np
from typing import List, Optional

from ..core.component import Component
from ..math.vector3 import Vector3
from ..utils.logger import Logger

class Mesh:
    """Mesh class that holds vertex data and handles OpenGL buffers"""
    
    def __init__(self, vertices: List[float], indices: List[int] = None, normals: List[float] = None, uvs: List[float] = None):
        self.vertices = np.array(vertices, dtype=np.float32)
        self.indices = np.array(indices, dtype=np.uint32) if indices else None
        self.normals = np.array(normals, dtype=np.float32) if normals else None
        self.uvs = np.array(uvs, dtype=np.float32) if uvs else None
        
        # OpenGL objects
        self.vao = None
        self.vbo = None
        self.ebo = None
        self.normal_vbo = None
        self.uv_vbo = None
        
        # Statistics
        self.triangle_count = 0
        
        self.logger = Logger()
        self._setup_buffers()
    
    def _setup_buffers(self):
        """Set up OpenGL buffers"""
        # Generate VAO
        self.vao = glGenVertexArrays(1)
        glBindVertexArray(self.vao)
        
        # Vertex buffer
        self.vbo = glGenBuffers(1)
        glBindBuffer(GL_ARRAY_BUFFER, self.vbo)
        glBufferData(GL_ARRAY_BUFFER, self.vertices.nbytes, self.vertices, GL_STATIC_DRAW)
        
        # Position attribute (location 0)
        glVertexAttribPointer(0, 3, GL_FLOAT, GL_FALSE, 0, None)
        glEnableVertexAttribArray(0)
        
        # Normal buffer
        if self.normals is not None:
            self.normal_vbo = glGenBuffers(1)
            glBindBuffer(GL_ARRAY_BUFFER, self.normal_vbo)
            glBufferData(GL_ARRAY_BUFFER, self.normals.nbytes, self.normals, GL_STATIC_DRAW)
            
            # Normal attribute (location 1)
            glVertexAttribPointer(1, 3, GL_FLOAT, GL_FALSE, 0, None)
            glEnableVertexAttribArray(1)
        
        # UV buffer
        if self.uvs is not None:
            self.uv_vbo = glGenBuffers(1)
            glBindBuffer(GL_ARRAY_BUFFER, self.uv_vbo)
            glBufferData(GL_ARRAY_BUFFER, self.uvs.nbytes, self.uvs, GL_STATIC_DRAW)
            
            # UV attribute (location 2)
            glVertexAttribPointer(2, 2, GL_FLOAT, GL_FALSE, 0, None)
            glEnableVertexAttribArray(2)
        
        # Index buffer
        if self.indices is not None:
            self.ebo = glGenBuffers(1)
            glBindBuffer(GL_ELEMENT_ARRAY_BUFFER, self.ebo)
            glBufferData(GL_ELEMENT_ARRAY_BUFFER, self.indices.nbytes, self.indices, GL_STATIC_DRAW)
            self.triangle_count = len(self.indices) // 3
        else:
            self.triangle_count = len(self.vertices) // 9  # 3 vertices per triangle, 3 components per vertex
        
        # Unbind
        glBindVertexArray(0)
        
        self.logger.debug(f"Mesh created with {self.triangle_count} triangles")
    
    def render(self):
        """Render the mesh"""
        if self.vao is None:
            return
        
        glBindVertexArray(self.vao)
        
        if self.indices is not None:
            glDrawElements(GL_TRIANGLES, len(self.indices), GL_UNSIGNED_INT, None)
        else:
            glDrawArrays(GL_TRIANGLES, 0, len(self.vertices) // 3)
        
        glBindVertexArray(0)
    
    def cleanup(self):
        """Clean up OpenGL resources"""
        if self.vao:
            glDeleteVertexArrays(1, [self.vao])
        if self.vbo:
            glDeleteBuffers(1, [self.vbo])
        if self.ebo:
            glDeleteBuffers(1, [self.ebo])
        if self.normal_vbo:
            glDeleteBuffers(1, [self.normal_vbo])
        if self.uv_vbo:
            glDeleteBuffers(1, [self.uv_vbo])
    
    @staticmethod
    def create_cube(size: float = 1.0):
        """Create a cube mesh"""
        half_size = size * 0.5
        
        vertices = [
            # Front face
            -half_size, -half_size,  half_size,  # 0
             half_size, -half_size,  half_size,  # 1
             half_size,  half_size,  half_size,  # 2
            -half_size,  half_size,  half_size,  # 3
            
            # Back face
            -half_size, -half_size, -half_size,  # 4
             half_size, -half_size, -half_size,  # 5
             half_size,  half_size, -half_size,  # 6
            -half_size,  half_size, -half_size,  # 7
        ]
        
        indices = [
            # Front face
            0, 1, 2, 2, 3, 0,
            # Back face
            4, 6, 5, 6, 4, 7,
            # Left face
            4, 0, 3, 3, 7, 4,
            # Right face
            1, 5, 6, 6, 2, 1,
            # Top face
            3, 2, 6, 6, 7, 3,
            # Bottom face
            4, 5, 1, 1, 0, 4,
        ]
        
        normals = [
            # Front face
            0, 0, 1, 0, 0, 1, 0, 0, 1, 0, 0, 1,
            # Back face
            0, 0, -1, 0, 0, -1, 0, 0, -1, 0, 0, -1,
        ]
        
        return Mesh(vertices, indices, normals)
    
    @staticmethod
    def create_sphere(radius: float = 1.0, segments: int = 32, rings: int = 16):
        """Create a sphere mesh"""
        vertices = []
        normals = []
        uvs = []
        indices = []
        
        # Generate vertices
        for ring in range(rings + 1):
            theta = ring * np.pi / rings
            sin_theta = np.sin(theta)
            cos_theta = np.cos(theta)
            
            for segment in range(segments + 1):
                phi = segment * 2 * np.pi / segments
                sin_phi = np.sin(phi)
                cos_phi = np.cos(phi)
                
                x = radius * sin_theta * cos_phi
                y = radius * cos_theta
                z = radius * sin_theta * sin_phi
                
                vertices.extend([x, y, z])
                normals.extend([x / radius, y / radius, z / radius])
                uvs.extend([segment / segments, ring / rings])
        
        # Generate indices
        for ring in range(rings):
            for segment in range(segments):
                current = ring * (segments + 1) + segment
                next_ring = (ring + 1) * (segments + 1) + segment
                
                indices.extend([
                    current, next_ring, current + 1,
                    current + 1, next_ring, next_ring + 1
                ])
        
        return Mesh(vertices, indices, normals, uvs)
    
    @staticmethod
    def create_plane(width: float = 1.0, height: float = 1.0):
        """Create a plane mesh"""
        half_width = width * 0.5
        half_height = height * 0.5
        
        vertices = [
            -half_width, 0, -half_height,
             half_width, 0, -half_height,
             half_width, 0,  half_height,
            -half_width, 0,  half_height,
        ]
        
        indices = [
            0, 1, 2, 2, 3, 0
        ]
        
        normals = [
            0, 1, 0, 0, 1, 0, 0, 1, 0, 0, 1, 0
        ]
        
        uvs = [
            0, 0, 1, 0, 1, 1, 0, 1
        ]
        
        return Mesh(vertices, indices, normals, uvs)

class MeshRenderer(Component):
    """Component that renders a mesh"""
    
    def __init__(self, mesh: Optional[Mesh] = None, material=None):
        super().__init__()
        self.mesh = mesh
        self.material = material
        self.cast_shadows = True
        self.receive_shadows = True
    
    def set_mesh(self, mesh: Mesh):
        """Set the mesh to render"""
        self.mesh = mesh
    
    def set_material(self, material):
        """Set the material to use for rendering"""
        self.material = material
