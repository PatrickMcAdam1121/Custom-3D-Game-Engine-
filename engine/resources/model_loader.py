"""
3D model loading utilities
"""

import os
from typing import Optional, Dict, List
from ..rendering.mesh import Mesh
from ..utils.logger import Logger

class ModelLoader:
    """Utility class for loading 3D models"""
    
    @staticmethod
    def load_model(filepath: str) -> Optional[Dict]:
        """Load a 3D model from file"""
        logger = Logger()
        
        if not os.path.exists(filepath):
            logger.error(f"Model file not found: {filepath}")
            return None
        
        file_ext = os.path.splitext(filepath)[1].lower()
        
        if file_ext == '.obj':
            return ModelLoader._load_obj(filepath)
        elif file_ext == '.ply':
            return ModelLoader._load_ply(filepath)
        else:
            logger.error(f"Unsupported model format: {file_ext}")
            return None
    
    @staticmethod
    def _load_obj(filepath: str) -> Optional[Dict]:
        """Load OBJ model file"""
        logger = Logger()
        
        try:
            vertices = []
            normals = []
            uvs = []
            faces = []
            
            with open(filepath, 'r') as file:
                for line in file:
                    parts = line.strip().split()
                    if not parts:
                        continue
                    
                    if parts[0] == 'v':  # Vertex
                        vertices.extend([float(parts[1]), float(parts[2]), float(parts[3])])
                    
                    elif parts[0] == 'vn':  # Normal
                        normals.extend([float(parts[1]), float(parts[2]), float(parts[3])])
                    
                    elif parts[0] == 'vt':  # UV coordinate
                        uvs.extend([float(parts[1]), float(parts[2])])
                    
                    elif parts[0] == 'f':  # Face
                        # Parse face indices (supports v, v/vt, v/vt/vn, v//vn formats)
                        face_vertices = []
                        for vertex_data in parts[1:]:
                            vertex_indices = vertex_data.split('/')
                            # OBJ indices are 1-based, convert to 0-based
                            vertex_index = int(vertex_indices[0]) - 1
                            face_vertices.append(vertex_index)
                        
                        # Triangulate face if it has more than 3 vertices
                        for i in range(1, len(face_vertices) - 1):
                            faces.extend([face_vertices[0], face_vertices[i], face_vertices[i + 1]])
            
            # Create mesh
            mesh = Mesh(vertices, faces, normals if normals else None, uvs if uvs else None)
            
            logger.info(f"Loaded OBJ model: {filepath}")
            return {
                'mesh': mesh,
                'vertex_count': len(vertices) // 3,
                'triangle_count': len(faces) // 3
            }
            
        except Exception as e:
            logger.error(f"Failed to load OBJ file {filepath}: {e}")
            return None
    
    @staticmethod
    def _load_ply(filepath: str) -> Optional[Dict]:
        """Load PLY model file (basic implementation)"""
        logger = Logger()
        
        try:
            vertices = []
            faces = []
            vertex_count = 0
            face_count = 0
            header_ended = False
            
            with open(filepath, 'r') as file:
                for line in file:
                    line = line.strip()
                    
                    if not header_ended:
                        if line.startswith('element vertex'):
                            vertex_count = int(line.split()[2])
                        elif line.startswith('element face'):
                            face_count = int(line.split()[2])
                        elif line == 'end_header':
                            header_ended = True
                        continue
                    
                    # Read vertex data
                    if len(vertices) < vertex_count * 3:
                        parts = line.split()
                        vertices.extend([float(parts[0]), float(parts[1]), float(parts[2])])
                    
                    # Read face data
                    elif len(faces) < face_count * 3:
                        parts = line.split()
                        if len(parts) >= 4 and parts[0] == '3':  # Triangle face
                            face_indices = [int(parts[1]), int(parts[2]), int(parts[3])]
                            faces.extend(face_indices)
            
            mesh = Mesh(vertices, faces)
            
            logger.info(f"Loaded PLY model: {filepath}")
            return {
                'mesh': mesh,
                'vertex_count': vertex_count,
                'triangle_count': face_count
            }
            
        except Exception as e:
            logger.error(f"Failed to load PLY file {filepath}: {e}")
            return None
    
    @staticmethod
    def create_primitive_models() -> Dict[str, Mesh]:
        """Create basic primitive meshes"""
        primitives = {}
        
        # Cube
        primitives['cube'] = Mesh.create_cube(1.0)
        
        # Sphere
        primitives['sphere'] = Mesh.create_sphere(1.0, 32, 16)
        
        # Plane
        primitives['plane'] = Mesh.create_plane(1.0, 1.0)
        
        return primitives
    
    @staticmethod
    def save_obj(mesh: Mesh, filepath: str) -> bool:
        """Save a mesh as OBJ file"""
        logger = Logger()
        
        try:
            with open(filepath, 'w') as file:
                # Write vertices
                vertices = mesh.vertices.reshape(-1, 3)
                for vertex in vertices:
                    file.write(f"v {vertex[0]} {vertex[1]} {vertex[2]}\n")
                
                # Write normals if available
                if mesh.normals is not None:
                    normals = mesh.normals.reshape(-1, 3)
                    for normal in normals:
                        file.write(f"vn {normal[0]} {normal[1]} {normal[2]}\n")
                
                # Write UV coordinates if available
                if mesh.uvs is not None:
                    uvs = mesh.uvs.reshape(-1, 2)
                    for uv in uvs:
                        file.write(f"vt {uv[0]} {uv[1]}\n")
                
                # Write faces
                if mesh.indices is not None:
                    indices = mesh.indices.reshape(-1, 3)
                    for face in indices:
                        # OBJ uses 1-based indices
                        file.write(f"f {face[0]+1} {face[1]+1} {face[2]+1}\n")
                
            logger.info(f"Saved mesh to OBJ file: {filepath}")
            return True
            
        except Exception as e:
            logger.error(f"Failed to save OBJ file {filepath}: {e}")
            return False
