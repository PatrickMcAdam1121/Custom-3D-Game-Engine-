#version 330 core

// Input vertex attributes
layout (location = 0) in vec3 aPos;      // Vertex position
layout (location = 1) in vec3 aNormal;   // Vertex normal
layout (location = 2) in vec2 aTexCoord; // Texture coordinates

// Transformation matrices
uniform mat4 u_model;      // Model matrix
uniform mat4 u_view;       // View matrix
uniform mat4 u_projection; // Projection matrix

// Output to fragment shader
out vec3 FragPos;    // World space position
out vec3 Normal;     // World space normal
out vec2 TexCoord;   // Texture coordinates

void main()
{
    // Calculate world space position
    vec4 worldPos = u_model * vec4(aPos, 1.0);
    FragPos = worldPos.xyz;
    
    // Transform normal to world space
    // Use normal matrix to handle non-uniform scaling
    Normal = mat3(transpose(inverse(u_model))) * aNormal;
    
    // Pass through texture coordinates
    TexCoord = aTexCoord;
    
    // Calculate final vertex position in clip space
    gl_Position = u_projection * u_view * worldPos;
}
