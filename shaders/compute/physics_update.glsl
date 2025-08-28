#version 430 core

// Local work group size
layout(local_size_x = 64, local_size_y = 1, local_size_z = 1) in;

// Physics object structure
struct PhysicsObject {
    vec3 position;
    float mass;
    vec3 velocity;
    float restitution;
    vec3 acceleration;
    float radius;
    vec4 bounds; // min_x, min_y, max_x, max_y for AABB
};

// Shader storage buffers
layout(std430, binding = 0) restrict buffer PhysicsBuffer {
    PhysicsObject objects[];
};

layout(std430, binding = 1) restrict buffer CollisionBuffer {
    int collision_pairs[];
};

// Uniforms
uniform float u_delta_time;
uniform vec3 u_gravity;
uniform float u_damping;
uniform int u_object_count;
uniform vec3 u_world_bounds_min;
uniform vec3 u_world_bounds_max;

void main() {
    uint index = gl_GlobalInvocationID.x;
    
    // Bounds check
    if (index >= u_object_count) {
        return;
    }
    
    // Get current object
    PhysicsObject obj = objects[index];
    
    // Apply gravity
    obj.acceleration = u_gravity;
    
    // Update velocity with acceleration
    obj.velocity += obj.acceleration * u_delta_time;
    
    // Apply damping
    obj.velocity *= (1.0 - u_damping * u_delta_time);
    
    // Update position
    obj.position += obj.velocity * u_delta_time;
    
    // World boundary collisions
    // X bounds
    if (obj.position.x - obj.radius < u_world_bounds_min.x) {
        obj.position.x = u_world_bounds_min.x + obj.radius;
        obj.velocity.x = -obj.velocity.x * obj.restitution;
    } else if (obj.position.x + obj.radius > u_world_bounds_max.x) {
        obj.position.x = u_world_bounds_max.x - obj.radius;
        obj.velocity.x = -obj.velocity.x * obj.restitution;
    }
    
    // Y bounds
    if (obj.position.y - obj.radius < u_world_bounds_min.y) {
        obj.position.y = u_world_bounds_min.y + obj.radius;
        obj.velocity.y = -obj.velocity.y * obj.restitution;
    } else if (obj.position.y + obj.radius > u_world_bounds_max.y) {
        obj.position.y = u_world_bounds_max.y - obj.radius;
        obj.velocity.y = -obj.velocity.y * obj.restitution;
    }
    
    // Z bounds
    if (obj.position.z - obj.radius < u_world_bounds_min.z) {
        obj.position.z = u_world_bounds_min.z + obj.radius;
        obj.velocity.z = -obj.velocity.z * obj.restitution;
    } else if (obj.position.z + obj.radius > u_world_bounds_max.z) {
        obj.position.z = u_world_bounds_max.z - obj.radius;
        obj.velocity.z = -obj.velocity.z * obj.restitution;
    }
    
    // Update AABB bounds
    obj.bounds.x = obj.position.x - obj.radius; // min_x
    obj.bounds.y = obj.position.y - obj.radius; // min_y
    obj.bounds.z = obj.position.x + obj.radius; // max_x
    obj.bounds.w = obj.position.y + obj.radius; // max_y
    
    // Write back updated object
    objects[index] = obj;
}