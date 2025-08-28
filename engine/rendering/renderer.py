"""
Main rendering system
"""

from OpenGL.GL import *
import numpy as np
from typing import List

from ..core.scene import Scene
from ..core.game_object import GameObject
from .camera import Camera
from .mesh import MeshRenderer
from .light import Light
from ..utils.logger import Logger

class Renderer:
    """Main renderer class that handles OpenGL rendering"""
    
    def __init__(self, width: int, height: int):
        self.width = width
        self.height = height
        self.logger = Logger()
        
        # Rendering statistics
        self.draw_calls = 0
        self.triangles_rendered = 0
        
        self.logger.info(f"Renderer initialized: {width}x{height}")
    
    def render_scene(self, scene: Scene):
        """Render a complete scene"""
        if not scene:
            return
        
        # Reset statistics
        self.draw_calls = 0
        self.triangles_rendered = 0
        
        # Find main camera
        main_camera = self._find_main_camera(scene)
        if not main_camera:
            self.logger.warning("No main camera found in scene")
            return
        
        # Collect lights
        lights = self._collect_lights(scene)
        
        # Collect renderable objects
        renderables = self._collect_renderables(scene)
        
        # Set up camera matrices
        view_matrix = main_camera.get_view_matrix()
        projection_matrix = main_camera.get_projection_matrix()
        
        # Render all objects
        for renderable in renderables:
            self._render_object(renderable, view_matrix, projection_matrix, lights)
    
    def _find_main_camera(self, scene: Scene) -> Camera:
        """Find the main camera in the scene"""
        for game_object in scene.game_objects:
            camera = game_object.get_component(Camera)
            if camera and camera.enabled:
                return camera
        return None
    
    def _collect_lights(self, scene: Scene) -> List[Light]:
        """Collect all lights in the scene"""
        lights = []
        for game_object in scene.game_objects:
            light = game_object.get_component(Light)
            if light and light.enabled:
                lights.append(light)
        return lights
    
    def _collect_renderables(self, scene: Scene) -> List[MeshRenderer]:
        """Collect all renderable objects in the scene"""
        renderables = []
        for game_object in scene.game_objects:
            mesh_renderer = game_object.get_component(MeshRenderer)
            if mesh_renderer and mesh_renderer.enabled and mesh_renderer.mesh:
                renderables.append(mesh_renderer)
        return renderables
    
    def _render_object(self, mesh_renderer: MeshRenderer, view_matrix, projection_matrix, lights: List[Light]):
        """Render a single object"""
        if not mesh_renderer.material or not mesh_renderer.material.shader:
            return
        
        # Use the object's material shader
        shader = mesh_renderer.material.shader
        shader.use()
        
        # Set matrices
        model_matrix = mesh_renderer.game_object.transform.get_matrix()
        shader.set_matrix4("u_model", model_matrix.data)
        shader.set_matrix4("u_view", view_matrix.data)
        shader.set_matrix4("u_projection", projection_matrix.data)
        
        # Set material properties
        mesh_renderer.material.apply(shader)
        
        # Set lighting
        self._set_lighting(shader, lights)
        
        # Render the mesh
        mesh_renderer.mesh.render()
        
        self.draw_calls += 1
        if hasattr(mesh_renderer.mesh, 'triangle_count'):
            self.triangles_rendered += mesh_renderer.mesh.triangle_count
    
    def _set_lighting(self, shader, lights: List[Light]):
        """Set lighting uniforms for the shader"""
        # Set ambient light
        shader.set_vector3("u_ambient_light", [0.2, 0.2, 0.2])
        
        # Set directional lights (up to 4)
        directional_count = 0
        for light in lights:
            if light.light_type == "directional" and directional_count < 4:
                direction = light.game_object.transform.get_forward()
                shader.set_vector3(f"u_directional_lights[{directional_count}].direction", 
                                 [direction.x, direction.y, direction.z])
                shader.set_vector3(f"u_directional_lights[{directional_count}].color", 
                                 [light.color.x, light.color.y, light.color.z])
                shader.set_float(f"u_directional_lights[{directional_count}].intensity", light.intensity)
                directional_count += 1
        
        shader.set_int("u_directional_light_count", directional_count)
    
    def get_stats(self):
        """Get rendering statistics"""
        return {
            "draw_calls": self.draw_calls,
            "triangles": self.triangles_rendered
        }
