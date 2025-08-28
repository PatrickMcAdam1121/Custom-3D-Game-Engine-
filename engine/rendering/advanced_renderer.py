"""
Advanced GPU-accelerated renderer with modern techniques
"""

import numpy as np
from OpenGL.GL import *
from typing import List, Optional, Tuple

from .renderer import Renderer
from .compute_shader import ComputeShader
from .shader import Shader
from ..core.scene import Scene
from ..math.vector3 import Vector3
from ..utils.logger import Logger

class AdvancedRenderer(Renderer):
    """GPU-accelerated renderer with advanced features"""
    
    def __init__(self, width: int, height: int):
        super().__init__(width, height)
        
        # Advanced rendering features
        self.enable_instancing = True
        self.enable_frustum_culling = True
        self.enable_occlusion_culling = False
        self.enable_temporal_upsampling = False
        
        # GPU culling
        self.culling_compute_shader: Optional[ComputeShader] = None
        self.indirect_buffer = None
        self.command_buffer = None
        
        # Instancing
        self.instance_buffers = {}
        self.max_instances = 10000
        
        # Advanced rendering pipelines
        self.depth_prepass_enabled = True
        self.shadow_mapping_enabled = True
        self.screen_space_reflections_enabled = True
        
        # Initialize advanced features
        self._initialize_gpu_culling()
        self._initialize_instancing()
        
        self.logger.info("Advanced GPU renderer initialized")
    
    def _initialize_gpu_culling(self):
        """Initialize GPU frustum culling"""
        culling_compute_source = """
        #version 430 core
        
        layout(local_size_x = 64, local_size_y = 1, local_size_z = 1) in;
        
        struct DrawCommand {
            uint count;
            uint instanceCount;
            uint first;
            uint baseInstance;
        };
        
        struct ObjectData {
            mat4 modelMatrix;
            vec4 boundingSphere; // xyz = center, w = radius
            uint materialID;
            uint visible;
            uint padding[2];
        };
        
        layout(std430, binding = 0) restrict buffer ObjectBuffer {
            ObjectData objects[];
        };
        
        layout(std430, binding = 1) restrict buffer CommandBuffer {
            DrawCommand commands[];
        };
        
        layout(std430, binding = 2) restrict buffer VisibleBuffer {
            uint visibleIndices[];
        };
        
        uniform mat4 u_view_projection;
        uniform vec4 u_frustum_planes[6];
        uniform int u_object_count;
        
        bool isInFrustum(vec3 center, float radius) {
            for (int i = 0; i < 6; i++) {
                if (dot(u_frustum_planes[i].xyz, center) + u_frustum_planes[i].w < -radius) {
                    return false;
                }
            }
            return true;
        }
        
        void main() {
            uint index = gl_GlobalInvocationID.x;
            if (index >= u_object_count) return;
            
            ObjectData obj = objects[index];
            vec3 worldCenter = (obj.modelMatrix * vec4(obj.boundingSphere.xyz, 1.0)).xyz;
            float worldRadius = obj.boundingSphere.w * length(obj.modelMatrix[0].xyz);
            
            bool visible = isInFrustum(worldCenter, worldRadius);
            objects[index].visible = visible ? 1u : 0u;
            
            if (visible) {
                uint visibleIndex = atomicAdd(visibleIndices[0], 1u);
                if (visibleIndex < u_object_count) {
                    visibleIndices[visibleIndex + 1] = index;
                }
            }
        }
        """
        
        try:
            self.culling_compute_shader = ComputeShader(culling_compute_source)
        except:
            self.logger.warning("Failed to create GPU culling compute shader")
    
    def _initialize_instancing(self):
        """Initialize GPU instancing system"""
        # Create instance data buffers for common object types
        self.instance_buffers = {
            'cube': self._create_instance_buffer(),
            'sphere': self._create_instance_buffer(),
            'quad': self._create_instance_buffer()
        }
    
    def _create_instance_buffer(self):
        """Create instance buffer for GPU instancing"""
        # Each instance: model matrix (16 floats) + material data (4 floats)
        buffer_id = glGenBuffers(1)
        glBindBuffer(GL_ARRAY_BUFFER, buffer_id)
        glBufferData(GL_ARRAY_BUFFER, self.max_instances * 20 * 4, None, GL_DYNAMIC_DRAW)
        glBindBuffer(GL_ARRAY_BUFFER, 0)
        return buffer_id
    
    def render_scene_advanced(self, scene: Scene):
        """Advanced GPU-accelerated scene rendering"""
        if not scene:
            return
        
        # Reset statistics
        self.draw_calls = 0
        self.triangles_rendered = 0
        
        # Find main camera
        main_camera = self._find_main_camera(scene)
        if not main_camera:
            return
        
        # Collect lights
        lights = self._collect_lights(scene)
        
        # Collect renderables and group by mesh type for instancing
        renderables = self._collect_renderables(scene)
        instanced_groups = self._group_for_instancing(renderables)
        
        # Set up camera matrices
        view_matrix = main_camera.get_view_matrix()
        projection_matrix = main_camera.get_projection_matrix()
        view_projection = projection_matrix @ view_matrix
        
        # GPU Frustum Culling
        if self.enable_frustum_culling and self.culling_compute_shader:
            self._perform_gpu_culling(view_projection, renderables)
        
        # Depth Pre-pass for early Z rejection
        if self.depth_prepass_enabled:
            self._depth_prepass(instanced_groups, view_matrix, projection_matrix)
        
        # Main rendering pass with instancing
        self._render_instanced_groups(instanced_groups, view_matrix, projection_matrix, lights)
        
        # Advanced post-processing
        self._perform_post_processing()
    
    def _group_for_instancing(self, renderables) -> dict:
        """Group renderables by mesh type for instancing"""
        groups = {}
        
        for renderable in renderables:
            mesh_renderer = renderable.get_component('MeshRenderer')
            if not mesh_renderer or not mesh_renderer.mesh:
                continue
            
            mesh_id = id(mesh_renderer.mesh)  # Use mesh object ID as key
            
            if mesh_id not in groups:
                groups[mesh_id] = {
                    'mesh': mesh_renderer.mesh,
                    'instances': []
                }
            
            # Collect instance data
            transform = renderable.transform
            model_matrix = transform.get_model_matrix()
            material_data = self._get_material_data(mesh_renderer.material)
            
            groups[mesh_id]['instances'].append({
                'model_matrix': model_matrix,
                'material_data': material_data,
                'game_object': renderable
            })
        
        return groups
    
    def _perform_gpu_culling(self, view_projection: np.ndarray, renderables):
        """Perform GPU frustum culling"""
        if not self.culling_compute_shader:
            return
        
        # Extract frustum planes from view-projection matrix
        frustum_planes = self._extract_frustum_planes(view_projection)
        
        # Update compute shader uniforms
        self.culling_compute_shader.use()
        self.culling_compute_shader.set_uniform_matrix4("u_view_projection", view_projection)
        self.culling_compute_shader.set_uniform_int("u_object_count", len(renderables))
        
        # Set frustum planes (this would need proper uniform array setting)
        for i, plane in enumerate(frustum_planes):
            self.culling_compute_shader.set_uniform_vec4(f"u_frustum_planes[{i}]", plane)
        
        # Dispatch compute shader
        work_groups = (len(renderables) + 63) // 64
        self.culling_compute_shader.dispatch(work_groups)
    
    def _extract_frustum_planes(self, view_projection: np.ndarray) -> List[np.ndarray]:
        """Extract frustum planes from view-projection matrix"""
        planes = []
        
        # Left plane
        planes.append(view_projection[3] + view_projection[0])
        # Right plane  
        planes.append(view_projection[3] - view_projection[0])
        # Bottom plane
        planes.append(view_projection[3] + view_projection[1])
        # Top plane
        planes.append(view_projection[3] - view_projection[1])
        # Near plane
        planes.append(view_projection[3] + view_projection[2])
        # Far plane
        planes.append(view_projection[3] - view_projection[2])
        
        # Normalize planes
        for i, plane in enumerate(planes):
            length = np.linalg.norm(plane[:3])
            if length > 0:
                planes[i] = plane / length
        
        return planes
    
    def _depth_prepass(self, instanced_groups: dict, view_matrix: np.ndarray, projection_matrix: np.ndarray):
        """Perform depth pre-pass for early Z rejection"""
        # Set up depth-only rendering
        glColorMask(GL_FALSE, GL_FALSE, GL_FALSE, GL_FALSE)
        glDepthMask(GL_TRUE)
        glEnable(GL_DEPTH_TEST)
        
        # Simple depth-only shader would be used here
        # For now, we'll skip the actual implementation
        
        # Restore color writing
        glColorMask(GL_TRUE, GL_TRUE, GL_TRUE, GL_TRUE)
    
    def _render_instanced_groups(self, instanced_groups: dict, view_matrix: np.ndarray, 
                                projection_matrix: np.ndarray, lights):
        """Render groups using GPU instancing"""
        for mesh_id, group in instanced_groups.items():
            if len(group['instances']) == 0:
                continue
            
            mesh = group['mesh']
            instances = group['instances']
            
            # Prepare instance data
            instance_data = []
            for instance in instances:
                # Model matrix (16 floats)
                model_matrix = instance['model_matrix'].flatten()
                # Material data (4 floats - simplified)
                material_data = instance['material_data']
                
                instance_data.extend(model_matrix)
                instance_data.extend(material_data)
            
            instance_array = np.array(instance_data, dtype=np.float32)
            
            # Update instance buffer
            buffer_id = self.instance_buffers.get('cube', self.instance_buffers[list(self.instance_buffers.keys())[0]])
            glBindBuffer(GL_ARRAY_BUFFER, buffer_id)
            glBufferSubData(GL_ARRAY_BUFFER, 0, instance_array.nbytes, instance_array)
            
            # Render instanced mesh
            self._render_mesh_instanced(mesh, len(instances), view_matrix, projection_matrix, lights)
            
            self.draw_calls += 1
            self.triangles_rendered += len(instances) * (mesh.vertex_count // 3 if hasattr(mesh, 'vertex_count') else 100)
    
    def _render_mesh_instanced(self, mesh, instance_count: int, view_matrix: np.ndarray, 
                              projection_matrix: np.ndarray, lights):
        """Render mesh with instancing"""
        # This would render the mesh with instancing
        # For now, we'll use a simplified approach
        pass
    
    def _get_material_data(self, material) -> List[float]:
        """Extract material data for GPU"""
        if not material:
            return [1.0, 1.0, 1.0, 1.0]  # Default white material
        
        return [
            getattr(material, 'metallic', 0.0),
            getattr(material, 'roughness', 0.5),
            getattr(material, 'emission', [0.0, 0.0, 0.0])[0] if hasattr(material, 'emission') else 0.0,
            1.0  # Alpha
        ]
    
    def _perform_post_processing(self):
        """Perform advanced GPU post-processing"""
        # This would include bloom, SSAO, screen-space reflections, etc.
        # Implementation would use compute shaders for each effect
        pass
    
    def get_performance_stats(self) -> dict:
        """Get rendering performance statistics"""
        return {
            'draw_calls': self.draw_calls,
            'triangles_rendered': self.triangles_rendered,
            'instancing_enabled': self.enable_instancing,
            'frustum_culling_enabled': self.enable_frustum_culling,
            'gpu_culling_available': self.culling_compute_shader is not None
        }
    
    def cleanup(self):
        """Clean up GPU resources"""
        if self.culling_compute_shader:
            self.culling_compute_shader.cleanup()
        
        for buffer_id in self.instance_buffers.values():
            if buffer_id:
                glDeleteBuffers(1, [buffer_id])