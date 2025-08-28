"""
Material system for shaders and rendering properties
"""

from typing import Optional, Dict, Any
from ..math.vector3 import Vector3
from .shader import Shader
from ..utils.logger import Logger

class Material:
    """Material class that defines rendering properties"""
    
    def __init__(self, shader: Optional[Shader] = None):
        self.shader = shader
        self.properties: Dict[str, Any] = {}
        self.logger = Logger()
        
        # Default material properties
        self.properties["color"] = Vector3(1.0, 1.0, 1.0)
        self.properties["metallic"] = 0.0
        self.properties["roughness"] = 0.5
        self.properties["emission"] = Vector3(0.0, 0.0, 0.0)
    
    def set_color(self, color: Vector3):
        """Set the base color of the material"""
        self.properties["color"] = color
    
    def set_metallic(self, metallic: float):
        """Set the metallic value (0.0 = dielectric, 1.0 = metallic)"""
        self.properties["metallic"] = max(0.0, min(1.0, metallic))
    
    def set_roughness(self, roughness: float):
        """Set the roughness value (0.0 = mirror, 1.0 = completely rough)"""
        self.properties["roughness"] = max(0.0, min(1.0, roughness))
    
    def set_emission(self, emission: Vector3):
        """Set the emission color"""
        self.properties["emission"] = emission
    
    def set_property(self, name: str, value: Any):
        """Set a custom property"""
        self.properties[name] = value
    
    def get_property(self, name: str, default: Any = None):
        """Get a property value"""
        return self.properties.get(name, default)
    
    def apply(self, shader: Shader):
        """Apply material properties to a shader"""
        if not shader:
            return
        
        # Apply common properties
        if "color" in self.properties:
            color = self.properties["color"]
            shader.set_vector3("u_material.color", [color.x, color.y, color.z])
        
        if "metallic" in self.properties:
            shader.set_float("u_material.metallic", self.properties["metallic"])
        
        if "roughness" in self.properties:
            shader.set_float("u_material.roughness", self.properties["roughness"])
        
        if "emission" in self.properties:
            emission = self.properties["emission"]
            shader.set_vector3("u_material.emission", [emission.x, emission.y, emission.z])
        
        # Apply custom properties
        for name, value in self.properties.items():
            if name not in ["color", "metallic", "roughness", "emission"]:
                if isinstance(value, Vector3):
                    shader.set_vector3(f"u_material.{name}", [value.x, value.y, value.z])
                elif isinstance(value, float):
                    shader.set_float(f"u_material.{name}", value)
                elif isinstance(value, int):
                    shader.set_int(f"u_material.{name}", value)
    
    def copy(self):
        """Create a copy of this material"""
        new_material = Material(self.shader)
        new_material.properties = self.properties.copy()
        return new_material
    
    @staticmethod
    def create_default():
        """Create a default material"""
        from .shader import Shader
        
        # Create default shader
        vertex_source = """
        #version 330 core
        layout (location = 0) in vec3 aPos;
        layout (location = 1) in vec3 aNormal;
        
        uniform mat4 u_model;
        uniform mat4 u_view;
        uniform mat4 u_projection;
        
        out vec3 FragPos;
        out vec3 Normal;
        
        void main()
        {
            FragPos = vec3(u_model * vec4(aPos, 1.0));
            Normal = mat3(transpose(inverse(u_model))) * aNormal;
            
            gl_Position = u_projection * u_view * vec4(FragPos, 1.0);
        }
        """
        
        fragment_source = """
        #version 330 core
        out vec4 FragColor;
        
        in vec3 FragPos;
        in vec3 Normal;
        
        struct Material {
            vec3 color;
            float metallic;
            float roughness;
            vec3 emission;
        };
        
        struct DirectionalLight {
            vec3 direction;
            vec3 color;
            float intensity;
        };
        
        uniform Material u_material;
        uniform vec3 u_ambient_light;
        uniform DirectionalLight u_directional_lights[4];
        uniform int u_directional_light_count;
        
        void main()
        {
            vec3 norm = normalize(Normal);
            vec3 result = u_ambient_light * u_material.color;
            
            // Calculate directional lighting
            for(int i = 0; i < u_directional_light_count; i++)
            {
                vec3 lightDir = normalize(-u_directional_lights[i].direction);
                float diff = max(dot(norm, lightDir), 0.0);
                vec3 diffuse = diff * u_directional_lights[i].color * u_directional_lights[i].intensity;
                result += diffuse * u_material.color;
            }
            
            // Add emission
            result += u_material.emission;
            
            FragColor = vec4(result, 1.0);
        }
        """
        
        shader = Shader(vertex_source, fragment_source)
        material = Material(shader)
        return material
    
    @staticmethod
    def create_unlit():
        """Create an unlit material"""
        from .shader import Shader
        
        vertex_source = """
        #version 330 core
        layout (location = 0) in vec3 aPos;
        
        uniform mat4 u_model;
        uniform mat4 u_view;
        uniform mat4 u_projection;
        
        void main()
        {
            gl_Position = u_projection * u_view * u_model * vec4(aPos, 1.0);
        }
        """
        
        fragment_source = """
        #version 330 core
        out vec4 FragColor;
        
        struct Material {
            vec3 color;
            float metallic;
            float roughness;
            vec3 emission;
        };
        
        uniform Material u_material;
        
        void main()
        {
            FragColor = vec4(u_material.color, 1.0);
        }
        """
        
        shader = Shader(vertex_source, fragment_source)
        material = Material(shader)
        return material
