#version 430 core

// Bloom post-processing compute shader
layout(local_size_x = 16, local_size_y = 16, local_size_z = 1) in;

// Input and output textures
layout(rgba16f, binding = 0) uniform image2D u_input_texture;
layout(rgba16f, binding = 1) uniform image2D u_output_texture;

// Uniforms
uniform float u_threshold;
uniform float u_intensity;
uniform int u_pass; // 0 = brightness extract, 1 = blur horizontal, 2 = blur vertical, 3 = combine

// Gaussian blur weights
const float weights[5] = float[](0.2270270270, 0.1945945946, 0.1216216216, 0.0540540541, 0.0162162162);

void main() {
    ivec2 coord = ivec2(gl_GlobalInvocationID.xy);
    ivec2 size = imageSize(u_input_texture);
    
    if (coord.x >= size.x || coord.y >= size.y) {
        return;
    }
    
    vec4 result = vec4(0.0);
    
    if (u_pass == 0) {
        // Brightness extraction pass
        vec4 color = imageLoad(u_input_texture, coord);
        float brightness = dot(color.rgb, vec3(0.2126, 0.7152, 0.0722));
        
        if (brightness > u_threshold) {
            result = color * u_intensity;
        } else {
            result = vec4(0.0);
        }
    }
    else if (u_pass == 1) {
        // Horizontal blur pass
        vec4 color = imageLoad(u_input_texture, coord) * weights[0];
        
        for (int i = 1; i < 5; i++) {
            color += imageLoad(u_input_texture, coord + ivec2(i, 0)) * weights[i];
            color += imageLoad(u_input_texture, coord - ivec2(i, 0)) * weights[i];
        }
        
        result = color;
    }
    else if (u_pass == 2) {
        // Vertical blur pass
        vec4 color = imageLoad(u_input_texture, coord) * weights[0];
        
        for (int i = 1; i < 5; i++) {
            color += imageLoad(u_input_texture, coord + ivec2(0, i)) * weights[i];
            color += imageLoad(u_input_texture, coord - ivec2(0, i)) * weights[i];
        }
        
        result = color;
    }
    else if (u_pass == 3) {
        // Combine pass (this would typically blend with the original scene)
        result = imageLoad(u_input_texture, coord);
    }
    
    imageStore(u_output_texture, coord, result);
}