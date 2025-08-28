#version 430 core

// Local work group size
layout(local_size_x = 256, local_size_y = 1, local_size_z = 1) in;

// Particle structure
struct Particle {
    vec3 position;
    float life;
    vec3 velocity;
    float size;
    vec4 color;
    vec3 acceleration;
    float padding;
};

// Shader storage buffer for particles
layout(std430, binding = 0) restrict buffer ParticleBuffer {
    Particle particles[];
};

// Uniforms
uniform float u_delta_time;
uniform float u_gravity;
uniform vec3 u_wind_force;
uniform float u_max_life;
uniform vec3 u_emitter_position;
uniform float u_emit_rate;
uniform int u_particle_count;

// Random number generation
uint hash(uint x) {
    x += (x << 10u);
    x ^= (x >>  6u);
    x += (x <<  3u);
    x ^= (x >> 11u);
    x += (x << 15u);
    return x;
}

float random(uint seed) {
    return float(hash(seed)) / 4294967295.0;
}

void main() {
    uint index = gl_GlobalInvocationID.x;
    
    // Bounds check
    if (index >= u_particle_count) {
        return;
    }
    
    // Get current particle
    Particle p = particles[index];
    
    // Update particle if alive
    if (p.life > 0.0) {
        // Apply forces
        vec3 totalForce = vec3(0.0, -u_gravity, 0.0) + u_wind_force;
        p.acceleration = totalForce;
        
        // Update velocity and position
        p.velocity += p.acceleration * u_delta_time;
        p.position += p.velocity * u_delta_time;
        
        // Update life
        p.life -= u_delta_time;
        
        // Fade out particle as it dies
        float life_ratio = p.life / u_max_life;
        p.color.a = life_ratio;
        
        // Ground collision (simple)
        if (p.position.y < 0.0) {
            p.position.y = 0.0;
            p.velocity.y = -p.velocity.y * 0.5; // Bounce with energy loss
        }
    } else {
        // Respawn particle at emitter
        uint seed = index + uint(u_delta_time * 1000.0);
        
        // Random position around emitter
        vec3 offset = vec3(
            (random(seed * 3u) - 0.5) * 2.0,
            random(seed * 7u) * 0.5,
            (random(seed * 11u) - 0.5) * 2.0
        );
        
        p.position = u_emitter_position + offset;
        
        // Random initial velocity
        p.velocity = vec3(
            (random(seed * 13u) - 0.5) * 10.0,
            random(seed * 17u) * 15.0 + 5.0,
            (random(seed * 19u) - 0.5) * 10.0
        );
        
        // Reset life
        p.life = u_max_life * (0.5 + random(seed * 23u) * 0.5);
        
        // Random size
        p.size = 0.1 + random(seed * 29u) * 0.2;
        
        // Random color variation
        p.color = vec4(
            0.8 + random(seed * 31u) * 0.2,
            0.6 + random(seed * 37u) * 0.4,
            0.2 + random(seed * 41u) * 0.3,
            1.0
        );
    }
    
    // Write back updated particle
    particles[index] = p;
}