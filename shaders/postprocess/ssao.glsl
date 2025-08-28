#version 430 core

// Screen Space Ambient Occlusion compute shader
layout(local_size_x = 16, local_size_y = 16, local_size_z = 1) in;

// Input textures
layout(rgba16f, binding = 0) uniform image2D u_position_texture;  // World positions
layout(rgba16f, binding = 1) uniform image2D u_normal_texture;    // World normals
layout(rgba16f, binding = 2) uniform image2D u_noise_texture;     // Noise for sampling
layout(r16f, binding = 3) uniform image2D u_output_texture;       // AO output

// Uniforms
uniform mat4 u_view_matrix;
uniform mat4 u_projection_matrix;
uniform float u_radius;
uniform float u_bias;
uniform int u_sample_count;
uniform vec2 u_screen_size;

// Sample kernel
uniform vec3 u_samples[64];

void main() {
    ivec2 coord = ivec2(gl_GlobalInvocationID.xy);
    ivec2 size = imageSize(u_output_texture);
    
    if (coord.x >= size.x || coord.y >= size.y) {
        return;
    }
    
    // Get position and normal
    vec3 fragPos = imageLoad(u_position_texture, coord).xyz;
    vec3 normal = normalize(imageLoad(u_normal_texture, coord).xyz);
    
    // Get noise for random rotation
    vec2 noiseCoord = vec2(coord) / 4.0; // Tile noise
    vec3 randomVec = imageLoad(u_noise_texture, ivec2(noiseCoord) % imageSize(u_noise_texture)).xyz;
    
    // Create TBN matrix
    vec3 tangent = normalize(randomVec - normal * dot(randomVec, normal));
    vec3 bitangent = cross(normal, tangent);
    mat3 TBN = mat3(tangent, bitangent, normal);
    
    float occlusion = 0.0;
    
    for (int i = 0; i < u_sample_count && i < 64; i++) {
        // Get sample position
        vec3 samplePos = TBN * u_samples[i];
        samplePos = fragPos + samplePos * u_radius;
        
        // Project sample to screen space
        vec4 offset = vec4(samplePos, 1.0);
        offset = u_projection_matrix * u_view_matrix * offset;
        offset.xyz /= offset.w;
        offset.xyz = offset.xyz * 0.5 + 0.5;
        
        // Get sample depth
        ivec2 sampleCoord = ivec2(offset.xy * u_screen_size);
        if (sampleCoord.x < 0 || sampleCoord.x >= size.x || 
            sampleCoord.y < 0 || sampleCoord.y >= size.y) {
            continue;
        }
        
        vec3 sampleDepthPos = imageLoad(u_position_texture, sampleCoord).xyz;
        float sampleDepth = (u_view_matrix * vec4(sampleDepthPos, 1.0)).z;
        float currentDepth = (u_view_matrix * vec4(samplePos, 1.0)).z;
        
        // Range check and accumulate
        float rangeCheck = smoothstep(0.0, 1.0, u_radius / abs(fragPos.z - sampleDepthPos.z));
        occlusion += (sampleDepth >= currentDepth + u_bias ? 1.0 : 0.0) * rangeCheck;
    }
    
    occlusion = 1.0 - (occlusion / float(u_sample_count));
    
    imageStore(u_output_texture, coord, vec4(occlusion));
}