"""
Advanced demo scene showcasing GPU-accelerated features
"""

import numpy as np
from engine.core.scene import Scene
from engine.core.game_object import GameObject
from engine.math.vector3 import Vector3
from engine.math.transform import Transform
from engine.rendering.camera import Camera
from engine.rendering.light import Light
from engine.rendering.mesh import MeshRenderer, Mesh
from engine.rendering.material import Material
from engine.rendering.particle_system import ParticleSystem
from engine.physics.gpu_physics import GPUPhysicsWorld, GPUPhysicsObject
from engine.utils.logger import Logger

class AdvancedDemoScene(Scene):
    """Advanced demo scene with GPU-accelerated features"""
    
    def __init__(self):
        super().__init__("Advanced GPU Demo")
        self.logger = Logger()
        self.gpu_physics_world = None
        self.particle_systems = []
        self.physics_objects = []
        
        self.setup_scene()
    
    def setup_scene(self):
        """Set up the advanced demo scene"""
        self.logger.info("Setting up advanced GPU demo scene...")
        
        # Create main camera
        self._create_camera()
        
        # Create advanced lighting
        self._create_advanced_lighting()
        
        # Create GPU physics demonstration
        self._create_gpu_physics_demo()
        
        # Create GPU particle systems
        self._create_particle_systems()
        
        # Create instanced objects for performance demonstration
        self._create_instanced_objects()
        
        self.logger.info("Advanced GPU demo scene setup complete")
    
    def _create_camera(self):
        """Create the main camera"""
        camera_obj = GameObject("MainCamera")
        camera_obj.transform.position = Vector3(0, 5, 10)
        camera_obj.transform.rotation = Vector3(-15, 0, 0)
        
        camera = Camera()
        camera.fov = 60.0
        camera.near_plane = 0.1
        camera.far_plane = 1000.0
        camera_obj.add_component(camera)
        
        self.add_game_object(camera_obj)
        self.camera_object = camera_obj
        
        self.logger.info("Advanced camera created")
    
    def _create_advanced_lighting(self):
        """Create advanced lighting setup"""
        # Main directional light (sun)
        sun_obj = GameObject("Sun")
        sun_light = Light()
        sun_light.light_type = "directional"
        sun_light.color = Vector3(1.0, 0.95, 0.8)
        sun_light.intensity = 3.0
        sun_light.direction = Vector3(-0.3, -1.0, -0.3)
        sun_obj.add_component(sun_light)
        self.add_game_object(sun_obj)
        
        # Multiple colored point lights for dynamic lighting
        light_colors = [
            (Vector3(1.0, 0.2, 0.2), Vector3(-10, 3, 0)),   # Red
            (Vector3(0.2, 1.0, 0.2), Vector3(10, 3, 0)),    # Green
            (Vector3(0.2, 0.2, 1.0), Vector3(0, 3, -10)),   # Blue
            (Vector3(1.0, 0.5, 0.2), Vector3(0, 3, 10)),    # Orange
        ]
        
        for i, (color, position) in enumerate(light_colors):
            light_obj = GameObject(f"PointLight_{i}")
            light_obj.transform.position = position
            
            point_light = Light()
            point_light.light_type = "point"
            point_light.color = color
            point_light.intensity = 5.0
            point_light.range = 20.0
            light_obj.add_component(point_light)
            
            self.add_game_object(light_obj)
        
        self.logger.info("Advanced lighting created")
    
    def _create_gpu_physics_demo(self):
        """Create GPU physics demonstration"""
        # Initialize GPU physics world
        self.gpu_physics_world = GPUPhysicsWorld(max_objects=500)
        
        # Create a grid of physics objects
        grid_size = 10
        spacing = 2.0
        
        for x in range(grid_size):
            for z in range(grid_size):
                # Create physics object
                position = Vector3(
                    (x - grid_size/2) * spacing,
                    10 + x * 0.5,  # Stagger heights
                    (z - grid_size/2) * spacing
                )
                
                physics_obj = GPUPhysicsObject(
                    position=position,
                    mass=1.0 + np.random.random() * 2.0,
                    radius=0.3 + np.random.random() * 0.4
                )
                
                # Add random initial velocity
                physics_obj.velocity = Vector3(
                    (np.random.random() - 0.5) * 2.0,
                    0,
                    (np.random.random() - 0.5) * 2.0
                )
                
                physics_index = self.gpu_physics_world.add_object(physics_obj)
                
                # Create visual representation
                visual_obj = GameObject(f"PhysicsObject_{x}_{z}")
                visual_obj.transform.position = position
                visual_obj.transform.scale = Vector3(physics_obj.radius * 2)
                
                # Create sphere mesh
                mesh = self._create_sphere_mesh()
                
                # Create material with varying properties
                material = Material()
                material.color = Vector3(
                    0.5 + np.random.random() * 0.5,
                    0.3 + np.random.random() * 0.4,
                    0.2 + np.random.random() * 0.6
                )
                material.metallic = np.random.random()
                material.roughness = 0.1 + np.random.random() * 0.8
                
                mesh_renderer = MeshRenderer()
                mesh_renderer.mesh = mesh
                mesh_renderer.material = material
                visual_obj.add_component(mesh_renderer)
                
                self.add_game_object(visual_obj)
                self.physics_objects.append((physics_index, visual_obj))
        
        self.logger.info("GPU physics demo created")
    
    def _create_particle_systems(self):
        """Create multiple GPU particle systems"""
        # Fire particle system
        fire_obj = GameObject("FireParticles")
        fire_obj.transform.position = Vector3(-15, 0, 0)
        
        fire_particles = ParticleSystem(max_particles=5000)
        fire_particles.particle_life = 3.0
        fire_particles.gravity = 2.0
        fire_particles.wind_force = Vector3(2.0, 0, 0)
        fire_obj.add_component(fire_particles)
        
        self.add_game_object(fire_obj)
        self.particle_systems.append(fire_particles)
        
        # Magic sparkles particle system
        sparkle_obj = GameObject("SparkleParticles")
        sparkle_obj.transform.position = Vector3(15, 5, 0)
        
        sparkle_particles = ParticleSystem(max_particles=3000)
        sparkle_particles.particle_life = 5.0
        sparkle_particles.gravity = -1.0  # Negative gravity for floating effect
        sparkle_particles.wind_force = Vector3(0, 0, 1.0)
        sparkle_obj.add_component(sparkle_particles)
        
        self.add_game_object(sparkle_obj)
        self.particle_systems.append(sparkle_particles)
        
        # Explosion particle system
        explosion_obj = GameObject("ExplosionParticles")
        explosion_obj.transform.position = Vector3(0, 15, -15)
        
        explosion_particles = ParticleSystem(max_particles=8000)
        explosion_particles.particle_life = 2.0
        explosion_particles.gravity = 15.0
        explosion_particles.wind_force = Vector3(0, 0, 0)
        explosion_obj.add_component(explosion_particles)
        
        self.add_game_object(explosion_obj)
        self.particle_systems.append(explosion_particles)
        
        self.logger.info("GPU particle systems created")
    
    def _create_instanced_objects(self):
        """Create many objects for instancing demonstration"""
        # Create a large field of grass-like objects
        grass_count = 1000
        field_size = 50
        
        for i in range(grass_count):
            grass_obj = GameObject(f"Grass_{i}")
            
            # Random position in field
            grass_obj.transform.position = Vector3(
                (np.random.random() - 0.5) * field_size,
                0,
                (np.random.random() - 0.5) * field_size
            )
            
            # Random rotation
            grass_obj.transform.rotation = Vector3(
                0,
                np.random.random() * 360,
                0
            )
            
            # Random scale
            scale = 0.5 + np.random.random() * 1.0
            grass_obj.transform.scale = Vector3(scale, scale * 2, scale)
            
            # Create simple blade mesh
            mesh = self._create_blade_mesh()
            
            # Green material with variation
            material = Material()
            green_variation = 0.3 + np.random.random() * 0.4
            material.color = Vector3(0.1, green_variation, 0.1)
            material.metallic = 0.0
            material.roughness = 0.8
            
            mesh_renderer = MeshRenderer()
            mesh_renderer.mesh = mesh
            mesh_renderer.material = material
            grass_obj.add_component(mesh_renderer)
            
            self.add_game_object(grass_obj)
        
        self.logger.info("Instanced objects created")
    
    def _create_sphere_mesh(self) -> Mesh:
        """Create a simple sphere mesh"""
        # Simplified sphere creation (in practice, would use proper sphere generation)
        vertices = np.array([
            # Front face
            [-1, -1,  1], [ 1, -1,  1], [ 1,  1,  1], [-1,  1,  1],
            # Back face
            [-1, -1, -1], [-1,  1, -1], [ 1,  1, -1], [ 1, -1, -1],
        ], dtype=np.float32)
        
        normals = np.array([
            [ 0,  0,  1], [ 0,  0,  1], [ 0,  0,  1], [ 0,  0,  1],
            [ 0,  0, -1], [ 0,  0, -1], [ 0,  0, -1], [ 0,  0, -1],
        ], dtype=np.float32)
        
        indices = np.array([
            0, 1, 2, 2, 3, 0,  # Front
            4, 5, 6, 6, 7, 4,  # Back
        ], dtype=np.uint32)
        
        mesh = Mesh()
        mesh.vertices = vertices
        mesh.normals = normals
        mesh.indices = indices
        mesh.setup_buffers()
        
        return mesh
    
    def _create_blade_mesh(self) -> Mesh:
        """Create a simple blade mesh for grass"""
        vertices = np.array([
            [-0.1, 0, 0], [0.1, 0, 0], [0, 1, 0]
        ], dtype=np.float32)
        
        normals = np.array([
            [0, 0, 1], [0, 0, 1], [0, 0, 1]
        ], dtype=np.float32)
        
        indices = np.array([0, 1, 2], dtype=np.uint32)
        
        mesh = Mesh()
        mesh.vertices = vertices
        mesh.normals = normals
        mesh.indices = indices
        mesh.setup_buffers()
        
        return mesh
    
    def update(self, delta_time: float):
        """Update the advanced demo scene"""
        super().update(delta_time)
        
        # Update GPU physics
        if self.gpu_physics_world:
            self.gpu_physics_world.update(delta_time)
            
            # Synchronize visual objects with physics objects
            for physics_index, visual_obj in self.physics_objects:
                position = self.gpu_physics_world.get_object_position(physics_index)
                visual_obj.transform.position = position
        
        # Update particle systems
        for particle_system in self.particle_systems:
            particle_system.update(delta_time)
        
        # Add some dynamic effects
        self._update_dynamic_effects(delta_time)
    
    def _update_dynamic_effects(self, delta_time: float):
        """Update dynamic effects like moving lights"""
        current_time = self.get_scene_time()
        
        # Move colored lights in circles
        for i, game_object in enumerate(self.game_objects):
            if "PointLight_" in game_object.name:
                light_index = int(game_object.name.split("_")[1])
                radius = 15.0
                speed = 0.5 + light_index * 0.2
                
                angle = current_time * speed + light_index * np.pi * 0.5
                game_object.transform.position = Vector3(
                    np.cos(angle) * radius,
                    3 + np.sin(current_time * 2 + light_index) * 2,
                    np.sin(angle) * radius
                )
    
    def get_scene_time(self) -> float:
        """Get scene time for animations"""
        import time
        return time.time()