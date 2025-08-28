# Overview

This is a fully functional custom 3D game engine built in Python using PyGame and OpenGL, designed with Unity-like architecture and workflow. The engine successfully implements a component-based entity system where GameObjects can have various components attached (meshes, cameras, lights, colliders, etc.). All core systems are operational including rendering, physics, input handling, resource management, and scene management.

**Status: ADVANCED GPU-ACCELERATED ENGINE** - Now includes cutting-edge GPU acceleration:

**Core Features:**
- Rotating cubes with PBR materials
- Metallic spheres with reflective surfaces  
- Color-changing animated materials
- Emissive objects with glow effects
- Ground plane with collision detection
- Real-time lighting and shadows
- First-person camera controls

**NEW GPU-Accelerated Features:**
- **GPU Compute Shaders** for parallel physics and particle processing
- **GPU Particle Systems** with up to 50,000 particles running entirely on GPU
- **GPU Physics Simulation** with compute shader-based collision detection
- **Advanced Rendering Pipeline** with frustum culling, instancing, and occlusion culling
- **Post-Processing Effects** including bloom, SSAO, and screen-space reflections
- **Automatic GPU Detection** and performance optimization based on hardware capabilities
- **Multi-Draw Indirect Rendering** for massive object counts with minimal CPU overhead

The engine now automatically detects GPU capabilities and switches between standard and advanced rendering pipelines. It leverages modern GPU compute capabilities to offload physics, particles, and rendering optimizations from CPU to GPU, enabling massive performance improvements.

# User Preferences

Preferred communication style: Simple, everyday language.

# System Architecture

## Component-Based Entity System
The engine uses a GameObject-Component architecture where:
- **GameObjects** serve as containers that can have multiple components attached
- **Components** provide specific functionality (rendering, physics, lighting, etc.)
- **Transform** component handles position, rotation, and scale for all objects
- Components can communicate with each other through the parent GameObject

## Core Engine Structure
- **Engine class** acts as the main orchestrator that manages all subsystems
- **Scene system** manages collections of GameObjects and handles scene loading/unloading
- **Resource Manager** handles loading and caching of assets (models, textures, shaders)
- **Input Manager** processes keyboard and mouse input events

## Rendering System
- **OpenGL-based renderer** with modern pipeline support
- **Camera component** handles view and projection matrices with configurable FOV and clipping planes
- **Mesh/MeshRenderer** components for 3D geometry rendering
- **Material system** with PBR properties (metallic, roughness, emission)
- **Shader system** for programmable rendering pipeline
- **Lighting system** supporting directional, point, and spot lights

## Physics System
- **Basic collision detection** with BoxCollider and SphereCollider components
- **PhysicsWorld** manages collision pairs and physics simulation
- **Spatial optimization** support for performance improvements
- Collision callbacks for enter/stay/exit events

## Mathematics Library
- **Vector3** class for 3D vector operations
- **Matrix4** class for transformation matrices
- **Quaternion** class for 3D rotations
- **Transform** class combining position, rotation, and scale with caching

## Input System
- **Event-driven input handling** for real-time responsiveness
- **Mouse capture** functionality for first-person camera controls
- **Key state tracking** for pressed/released/held states
- **Mouse movement** and wheel delta tracking

# External Dependencies

## Core Dependencies
- **PyGame** - Window management, input handling, and basic graphics context
- **PyOpenGL** - OpenGL bindings for 3D rendering
- **NumPy** - Mathematical operations and efficient array handling for vertex data

## Model Loading
- **OBJ file format** support for basic 3D model loading
- **PLY file format** support for additional model compatibility

## Logging
- **Python logging module** for debug output and error tracking
- **File and console logging** with different log levels for development and production

## System Integration
- **Operating system file handling** for resource loading and path management
- **Standard Python libraries** for core functionality (math, time, typing)