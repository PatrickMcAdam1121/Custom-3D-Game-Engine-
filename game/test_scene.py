"""
Test scene demonstrating engine capabilities
"""

import math
import pygame
from engine.core.scene import Scene
from engine.core.game_object import GameObject
from engine.rendering.camera import Camera
from engine.rendering.mesh import Mesh, MeshRenderer
from engine.rendering.material import Material
from engine.rendering.light import Light
from engine.physics.collider import BoxCollider, SphereCollider
from engine.math.vector3 import Vector3
from engine.math.quaternion import Quaternion
from engine.input.input_manager import InputManager
from engine.utils.logger import Logger

class CameraController:
    """Simple camera controller for testing"""
    
    def __init__(self, camera_object, input_manager):
        self.camera_object = camera_object
        self.camera = camera_object.get_component(Camera)
        self.input_manager = input_manager
        self.movement_speed = 5.0
        self.rotation_speed = 2.0
        self.mouse_captured = False
        self.logger = Logger()
    
    def update(self, delta_time):
        """Update camera based on input"""
        if not self.camera:
            return
        
        # Toggle mouse capture with ESC
        if self.input_manager.is_escape_pressed():
            self.mouse_captured = not self.mouse_captured
            self.input_manager.set_mouse_captured(self.mouse_captured)
            self.logger.info(f"Mouse capture: {self.mouse_captured}")
        
        # Movement
        movement_delta = self.movement_speed * delta_time
        
        if self.input_manager.is_w_pressed():
            self.camera.move_forward(movement_delta)
        if self.input_manager.is_s_pressed():
            self.camera.move_backward(movement_delta)
        if self.input_manager.is_a_pressed():
            self.camera.move_left(movement_delta)
        if self.input_manager.is_d_pressed():
            self.camera.move_right(movement_delta)
        if self.input_manager.is_space_pressed():
            self.camera.move_up(movement_delta)
        if self.input_manager.is_shift_pressed():
            self.camera.move_down(movement_delta)
        
        # Mouse look
        if self.mouse_captured:
            mouse_delta = self.input_manager.get_mouse_delta()
            if mouse_delta[0] != 0 or mouse_delta[1] != 0:
                yaw_delta = -mouse_delta[0] * self.camera.mouse_sensitivity
                pitch_delta = -mouse_delta[1] * self.camera.mouse_sensitivity
                
                self.camera.rotate_yaw(yaw_delta)
                self.camera.rotate_pitch(pitch_delta)

class RotatingObject:
    """Component that rotates an object"""
    
    def __init__(self, game_object, rotation_speed=1.0):
        self.game_object = game_object
        self.rotation_speed = rotation_speed
        self.current_rotation = 0.0
    
    def update(self, delta_time):
        """Update rotation"""
        self.current_rotation += self.rotation_speed * delta_time
        
        # Create rotation around Y axis
        rotation = Quaternion.from_axis_angle(Vector3.up(), self.current_rotation)
        self.game_object.transform.rotation = rotation

class ColorChangingMaterial:
    """Component that changes material color over time"""
    
    def __init__(self, mesh_renderer, speed=1.0):
        self.mesh_renderer = mesh_renderer
        self.speed = speed
        self.time = 0.0
    
    def update(self, delta_time):
        """Update material color"""
        if not self.mesh_renderer or not self.mesh_renderer.material:
            return
        
        self.time += delta_time * self.speed
        
        # Create rainbow effect
        r = (math.sin(self.time) + 1.0) * 0.5
        g = (math.sin(self.time + 2.094) + 1.0) * 0.5  # 2π/3
        b = (math.sin(self.time + 4.188) + 1.0) * 0.5  # 4π/3
        
        self.mesh_renderer.material.set_color(Vector3(r, g, b))

class TestScene(Scene):
    """Test scene that demonstrates various engine features"""
    
    def __init__(self):
        super().__init__("Test Scene")
        self.logger = Logger()
        self.camera_controller = None
        self.rotating_objects = []
        self.color_changing_materials = []
        self.collision_test_objects = []
        
        # Performance tracking
        self.frame_count = 0
        self.fps_timer = 0.0
    
    def on_load(self):
        """Set up the test scene"""
        super().on_load()
        
        self.logger.info("Setting up test scene...")
        
        # Create camera
        self._create_camera()
        
        # Create lighting
        self._create_lighting()
        
        # Create test objects
        self._create_test_objects()
        
        # Create collision test objects
        self._create_collision_objects()
        
        # Create ground plane
        self._create_ground()
        
        self.logger.info("Test scene setup complete")
    
    def _create_camera(self):
        """Create and configure the main camera"""
        camera_object = GameObject("Main Camera")
        camera_object.transform.position = Vector3(0, 2, 5)
        
        # Add camera component
        camera = Camera(fov=60.0, near=0.1, far=1000.0)
        camera_object.add_component(camera)
        
        # Set up camera controller
        from engine.core.engine import Engine
        # We need to get the input manager from the engine
        # For now, we'll set this up in the update method
        
        self.add_game_object(camera_object)
        self.camera_object = camera_object
        
        self.logger.info("Main camera created")
    
    def _create_lighting(self):
        """Create scene lighting"""
        # Main directional light (sun)
        sun_light = GameObject("Directional Light")
        sun_light.transform.position = Vector3(0, 10, 0)
        sun_light.transform.rotate_around_axis(Vector3.right(), math.radians(-45))
        
        directional_light = Light.create_directional(
            color=Vector3(1.0, 0.95, 0.8),
            intensity=1.2
        )
        sun_light.add_component(directional_light)
        
        self.add_game_object(sun_light)
        
        # Point light for additional illumination
        point_light_obj = GameObject("Point Light")
        point_light_obj.transform.position = Vector3(-3, 3, 2)
        
        point_light = Light.create_point(
            color=Vector3(0.8, 0.8, 1.0),
            intensity=0.8,
            range_value=10.0
        )
        point_light_obj.add_component(point_light)
        
        self.add_game_object(point_light_obj)
        
        self.logger.info("Scene lighting created")
    
    def _create_test_objects(self):
        """Create various test objects to showcase rendering"""
        # Rotating cube
        cube_obj = GameObject("Rotating Cube")
        cube_obj.transform.position = Vector3(-2, 1, 0)
        
        cube_mesh = Mesh.create_cube(1.0)
        cube_renderer = MeshRenderer(cube_mesh)
        cube_material = Material.create_default()
        cube_material.set_color(Vector3(0.8, 0.2, 0.2))
        cube_material.set_metallic(0.1)
        cube_material.set_roughness(0.3)
        cube_renderer.set_material(cube_material)
        
        cube_obj.add_component(cube_renderer)
        
        # Add rotation behavior
        rotating_behavior = RotatingObject(cube_obj, rotation_speed=1.0)
        self.rotating_objects.append(rotating_behavior)
        
        self.add_game_object(cube_obj)
        
        # Metallic sphere
        sphere_obj = GameObject("Metallic Sphere")
        sphere_obj.transform.position = Vector3(0, 1, 0)
        
        sphere_mesh = Mesh.create_sphere(0.8, 32, 16)
        sphere_renderer = MeshRenderer(sphere_mesh)
        sphere_material = Material.create_default()
        sphere_material.set_color(Vector3(0.7, 0.7, 0.9))
        sphere_material.set_metallic(0.9)
        sphere_material.set_roughness(0.1)
        sphere_renderer.set_material(sphere_material)
        
        sphere_obj.add_component(sphere_renderer)
        
        self.add_game_object(sphere_obj)
        
        # Color-changing rough sphere
        color_sphere_obj = GameObject("Color Sphere")
        color_sphere_obj.transform.position = Vector3(2, 1, 0)
        
        color_sphere_mesh = Mesh.create_sphere(0.7, 24, 12)
        color_sphere_renderer = MeshRenderer(color_sphere_mesh)
        color_sphere_material = Material.create_default()
        color_sphere_material.set_color(Vector3(1.0, 1.0, 1.0))
        color_sphere_material.set_metallic(0.0)
        color_sphere_material.set_roughness(0.8)
        color_sphere_renderer.set_material(color_sphere_material)
        
        color_sphere_obj.add_component(color_sphere_renderer)
        
        # Add color changing behavior
        color_behavior = ColorChangingMaterial(color_sphere_renderer, speed=2.0)
        self.color_changing_materials.append(color_behavior)
        
        self.add_game_object(color_sphere_obj)
        
        # Emissive cube
        emissive_obj = GameObject("Emissive Cube")
        emissive_obj.transform.position = Vector3(0, 1, 2)
        emissive_obj.transform.scale = Vector3(0.5, 0.5, 0.5)
        
        emissive_mesh = Mesh.create_cube(1.0)
        emissive_renderer = MeshRenderer(emissive_mesh)
        emissive_material = Material.create_default()
        emissive_material.set_color(Vector3(0.1, 0.1, 0.1))
        emissive_material.set_emission(Vector3(0.5, 1.0, 0.2))
        emissive_renderer.set_material(emissive_material)
        
        emissive_obj.add_component(emissive_renderer)
        
        # Make it rotate slowly
        emissive_rotating = RotatingObject(emissive_obj, rotation_speed=0.5)
        self.rotating_objects.append(emissive_rotating)
        
        self.add_game_object(emissive_obj)
        
        self.logger.info("Test objects created")
    
    def _create_collision_objects(self):
        """Create objects for collision testing"""
        # Box collider test
        box_collider_obj = GameObject("Box Collider")
        box_collider_obj.transform.position = Vector3(-4, 0.5, 0)
        box_collider_obj.tag = "CollisionTest"
        
        box_mesh = Mesh.create_cube(1.0)
        box_renderer = MeshRenderer(box_mesh)
        box_material = Material.create_default()
        box_material.set_color(Vector3(0.2, 0.8, 0.2))
        box_renderer.set_material(box_material)
        
        box_collider_obj.add_component(box_renderer)
        
        # Add box collider
        box_collider = BoxCollider(Vector3(1.0, 1.0, 1.0))
        box_collider_obj.add_component(box_collider)
        
        self.add_game_object(box_collider_obj)
        self.collision_test_objects.append(box_collider_obj)
        
        # Sphere collider test
        sphere_collider_obj = GameObject("Sphere Collider")
        sphere_collider_obj.transform.position = Vector3(4, 0.5, 0)
        sphere_collider_obj.tag = "CollisionTest"
        
        sphere_collider_mesh = Mesh.create_sphere(0.5, 16, 8)
        sphere_collider_renderer = MeshRenderer(sphere_collider_mesh)
        sphere_collider_material = Material.create_default()
        sphere_collider_material.set_color(Vector3(0.8, 0.2, 0.8))
        sphere_collider_renderer.set_material(sphere_collider_material)
        
        sphere_collider_obj.add_component(sphere_collider_renderer)
        
        # Add sphere collider
        sphere_collider = SphereCollider(0.5)
        sphere_collider_obj.add_component(sphere_collider)
        
        self.add_game_object(sphere_collider_obj)
        self.collision_test_objects.append(sphere_collider_obj)
        
        self.logger.info("Collision test objects created")
    
    def _create_ground(self):
        """Create ground plane"""
        ground_obj = GameObject("Ground")
        ground_obj.transform.position = Vector3(0, 0, 0)
        ground_obj.transform.scale = Vector3(20, 1, 20)
        
        ground_mesh = Mesh.create_plane(1.0, 1.0)
        ground_renderer = MeshRenderer(ground_mesh)
        ground_material = Material.create_default()
        ground_material.set_color(Vector3(0.5, 0.5, 0.5))
        ground_material.set_metallic(0.0)
        ground_material.set_roughness(0.9)
        ground_renderer.set_material(ground_material)
        
        ground_obj.add_component(ground_renderer)
        
        # Add large box collider for ground
        ground_collider = BoxCollider(Vector3(20, 0.1, 20))
        ground_obj.add_component(ground_collider)
        
        self.add_game_object(ground_obj)
        
        self.logger.info("Ground plane created")
    
    def update(self, delta_time: float):
        """Update the test scene"""
        super().update(delta_time)
        
        # Set up camera controller if not done yet
        if not self.camera_controller and hasattr(self, 'camera_object'):
            # Get the input manager from the engine
            # We'll use a simpler approach and pass the input manager when needed
            self.camera_controller = True  # Mark as initialized
            self.logger.info("Camera controller set up")
        
        # Update rotating objects
        for rotating_obj in self.rotating_objects:
            rotating_obj.update(delta_time)
        
        # Update color changing materials
        for color_material in self.color_changing_materials:
            color_material.update(delta_time)
        
        # Update FPS counter
        self.frame_count += 1
        self.fps_timer += delta_time
        
        if self.fps_timer >= 1.0:  # Log FPS every second
            fps = self.frame_count / self.fps_timer
            self.logger.log_fps(fps)
            self.frame_count = 0
            self.fps_timer = 0.0
        
        # Simple physics simulation - make some objects bounce
        for obj in self.collision_test_objects:
            if obj.name == "Box Collider":
                # Make the box move up and down
                time_factor = pygame.time.get_ticks() * 0.001
                obj.transform.position.y = 0.5 + math.sin(time_factor) * 0.3
            elif obj.name == "Sphere Collider":
                # Make the sphere orbit
                time_factor = pygame.time.get_ticks() * 0.0005
                obj.transform.position.x = 4 + math.cos(time_factor) * 2
                obj.transform.position.z = math.sin(time_factor) * 2
    
    def on_unload(self):
        """Clean up when scene is unloaded"""
        super().on_unload()
        
        # Clear behavior lists
        self.rotating_objects.clear()
        self.color_changing_materials.clear()
        self.collision_test_objects.clear()
        
        self.logger.info("Test scene unloaded and cleaned up")
