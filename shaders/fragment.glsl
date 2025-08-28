#version 330 core

// Input from vertex shader
in vec3 FragPos;    // World space position
in vec3 Normal;     // World space normal
in vec2 TexCoord;   // Texture coordinates

// Output color
out vec4 FragColor;

// Material properties
struct Material {
    vec3 color;        // Base color
    float metallic;    // Metallic factor (0.0 = dielectric, 1.0 = metallic)
    float roughness;   // Roughness factor (0.0 = mirror, 1.0 = completely rough)
    vec3 emission;     // Emission color
    float alpha;       // Transparency
};

// Directional light
struct DirectionalLight {
    vec3 direction;    // Light direction (world space)
    vec3 color;        // Light color
    float intensity;   // Light intensity
};

// Point light
struct PointLight {
    vec3 position;     // Light position (world space)
    vec3 color;        // Light color
    float intensity;   // Light intensity
    float range;       // Light range
    float constant;    // Constant attenuation
    float linear;      // Linear attenuation
    float quadratic;   // Quadratic attenuation
};

// Spot light
struct SpotLight {
    vec3 position;     // Light position (world space)
    vec3 direction;    // Light direction (world space)
    vec3 color;        // Light color
    float intensity;   // Light intensity
    float range;       // Light range
    float innerCone;   // Inner cone angle (cosine)
    float outerCone;   // Outer cone angle (cosine)
};

// Uniforms
uniform Material u_material;
uniform vec3 u_camera_position;
uniform vec3 u_ambient_light;

// Lighting arrays
uniform DirectionalLight u_directional_lights[4];
uniform PointLight u_point_lights[8];
uniform SpotLight u_spot_lights[8];

uniform int u_directional_light_count;
uniform int u_point_light_count;
uniform int u_spot_light_count;

// Texture samplers
uniform sampler2D u_albedo_texture;
uniform sampler2D u_normal_texture;
uniform sampler2D u_metallic_roughness_texture;
uniform bool u_use_albedo_texture;
uniform bool u_use_normal_texture;
uniform bool u_use_metallic_roughness_texture;

// Constants
const float PI = 3.14159265359;

// PBR helper functions
vec3 getNormalFromMap()
{
    if (!u_use_normal_texture) {
        return normalize(Normal);
    }
    
    vec3 tangentNormal = texture(u_normal_texture, TexCoord).xyz * 2.0 - 1.0;
    
    // For simplicity, we'll just use the world normal
    // In a full implementation, you'd need tangent space calculations
    return normalize(Normal);
}

float DistributionGGX(vec3 N, vec3 H, float roughness)
{
    float a = roughness * roughness;
    float a2 = a * a;
    float NdotH = max(dot(N, H), 0.0);
    float NdotH2 = NdotH * NdotH;

    float num = a2;
    float denom = (NdotH2 * (a2 - 1.0) + 1.0);
    denom = PI * denom * denom;

    return num / denom;
}

float GeometrySchlickGGX(float NdotV, float roughness)
{
    float r = (roughness + 1.0);
    float k = (r * r) / 8.0;

    float num = NdotV;
    float denom = NdotV * (1.0 - k) + k;

    return num / denom;
}

float GeometrySmith(vec3 N, vec3 V, vec3 L, float roughness)
{
    float NdotV = max(dot(N, V), 0.0);
    float NdotL = max(dot(N, L), 0.0);
    float ggx2 = GeometrySchlickGGX(NdotV, roughness);
    float ggx1 = GeometrySchlickGGX(NdotL, roughness);

    return ggx1 * ggx2;
}

vec3 fresnelSchlick(float cosTheta, vec3 F0)
{
    return F0 + (1.0 - F0) * pow(clamp(1.0 - cosTheta, 0.0, 1.0), 5.0);
}

// Calculate directional light contribution
vec3 calculateDirectionalLight(DirectionalLight light, vec3 normal, vec3 viewDir, vec3 albedo, float metallic, float roughness, vec3 F0)
{
    vec3 lightDir = normalize(-light.direction);
    vec3 halfwayDir = normalize(lightDir + viewDir);
    
    // Calculate radiance
    vec3 radiance = light.color * light.intensity;
    
    // Cook-Torrance BRDF
    float NDF = DistributionGGX(normal, halfwayDir, roughness);
    float G = GeometrySmith(normal, viewDir, lightDir, roughness);
    vec3 F = fresnelSchlick(max(dot(halfwayDir, viewDir), 0.0), F0);
    
    vec3 kS = F;
    vec3 kD = vec3(1.0) - kS;
    kD *= 1.0 - metallic;
    
    vec3 numerator = NDF * G * F;
    float denominator = 4.0 * max(dot(normal, viewDir), 0.0) * max(dot(normal, lightDir), 0.0) + 0.0001;
    vec3 specular = numerator / denominator;
    
    float NdotL = max(dot(normal, lightDir), 0.0);
    return (kD * albedo / PI + specular) * radiance * NdotL;
}

// Calculate point light contribution
vec3 calculatePointLight(PointLight light, vec3 normal, vec3 viewDir, vec3 fragPos, vec3 albedo, float metallic, float roughness, vec3 F0)
{
    vec3 lightDir = normalize(light.position - fragPos);
    vec3 halfwayDir = normalize(lightDir + viewDir);
    
    // Calculate attenuation
    float distance = length(light.position - fragPos);
    float attenuation = 1.0 / (light.constant + light.linear * distance + light.quadratic * (distance * distance));
    
    // Calculate radiance
    vec3 radiance = light.color * light.intensity * attenuation;
    
    // Cook-Torrance BRDF
    float NDF = DistributionGGX(normal, halfwayDir, roughness);
    float G = GeometrySmith(normal, viewDir, lightDir, roughness);
    vec3 F = fresnelSchlick(max(dot(halfwayDir, viewDir), 0.0), F0);
    
    vec3 kS = F;
    vec3 kD = vec3(1.0) - kS;
    kD *= 1.0 - metallic;
    
    vec3 numerator = NDF * G * F;
    float denominator = 4.0 * max(dot(normal, viewDir), 0.0) * max(dot(normal, lightDir), 0.0) + 0.0001;
    vec3 specular = numerator / denominator;
    
    float NdotL = max(dot(normal, lightDir), 0.0);
    return (kD * albedo / PI + specular) * radiance * NdotL;
}

// Calculate spot light contribution
vec3 calculateSpotLight(SpotLight light, vec3 normal, vec3 viewDir, vec3 fragPos, vec3 albedo, float metallic, float roughness, vec3 F0)
{
    vec3 lightDir = normalize(light.position - fragPos);
    vec3 halfwayDir = normalize(lightDir + viewDir);
    
    // Calculate attenuation
    float distance = length(light.position - fragPos);
    float attenuation = 1.0 / (1.0 + 0.09 * distance + 0.032 * (distance * distance));
    
    // Spotlight intensity
    float theta = dot(lightDir, normalize(-light.direction));
    float epsilon = light.innerCone - light.outerCone;
    float intensity = clamp((theta - light.outerCone) / epsilon, 0.0, 1.0);
    
    // Calculate radiance
    vec3 radiance = light.color * light.intensity * attenuation * intensity;
    
    // Cook-Torrance BRDF
    float NDF = DistributionGGX(normal, halfwayDir, roughness);
    float G = GeometrySmith(normal, viewDir, lightDir, roughness);
    vec3 F = fresnelSchlick(max(dot(halfwayDir, viewDir), 0.0), F0);
    
    vec3 kS = F;
    vec3 kD = vec3(1.0) - kS;
    kD *= 1.0 - metallic;
    
    vec3 numerator = NDF * G * F;
    float denominator = 4.0 * max(dot(normal, viewDir), 0.0) * max(dot(normal, lightDir), 0.0) + 0.0001;
    vec3 specular = numerator / denominator;
    
    float NdotL = max(dot(normal, lightDir), 0.0);
    return (kD * albedo / PI + specular) * radiance * NdotL;
}

void main()
{
    // Get material properties
    vec3 albedo = u_material.color;
    float metallic = u_material.metallic;
    float roughness = u_material.roughness;
    vec3 emission = u_material.emission;
    
    // Apply textures if available
    if (u_use_albedo_texture) {
        vec4 albedoTexture = texture(u_albedo_texture, TexCoord);
        albedo *= albedoTexture.rgb;
    }
    
    if (u_use_metallic_roughness_texture) {
        vec3 metallicRoughness = texture(u_metallic_roughness_texture, TexCoord).rgb;
        metallic *= metallicRoughness.b;  // Blue channel for metallic
        roughness *= metallicRoughness.g; // Green channel for roughness
    }
    
    // Get normal
    vec3 normal = getNormalFromMap();
    
    // Calculate view direction
    vec3 viewDir = normalize(u_camera_position - FragPos);
    
    // Calculate F0 (surface reflection at zero incidence)
    vec3 F0 = vec3(0.04);
    F0 = mix(F0, albedo, metallic);
    
    // Start with ambient lighting
    vec3 color = u_ambient_light * albedo;
    
    // Add directional lights
    for (int i = 0; i < u_directional_light_count && i < 4; i++) {
        color += calculateDirectionalLight(u_directional_lights[i], normal, viewDir, albedo, metallic, roughness, F0);
    }
    
    // Add point lights
    for (int i = 0; i < u_point_light_count && i < 8; i++) {
        color += calculatePointLight(u_point_lights[i], normal, viewDir, FragPos, albedo, metallic, roughness, F0);
    }
    
    // Add spot lights
    for (int i = 0; i < u_spot_light_count && i < 8; i++) {
        color += calculateSpotLight(u_spot_lights[i], normal, viewDir, FragPos, albedo, metallic, roughness, F0);
    }
    
    // Add emission
    color += emission;
    
    // HDR tonemapping (simple Reinhard)
    color = color / (color + vec3(1.0));
    
    // Gamma correction
    color = pow(color, vec3(1.0/2.2));
    
    // Output final color
    FragColor = vec4(color, 1.0);
}
