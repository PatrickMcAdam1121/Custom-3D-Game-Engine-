"""
Resource management system for assets
"""

from typing import Dict, Any, Optional
import os
from ..utils.logger import Logger

class ResourceManager:
    """Manages loading and caching of game resources"""
    
    def __init__(self):
        self.resources: Dict[str, Any] = {}
        self.resource_paths: Dict[str, str] = {}
        self.logger = Logger()
        
        # Default resource paths
        self.base_paths = {
            'textures': 'assets/textures/',
            'models': 'assets/models/',
            'shaders': 'shaders/',
            'audio': 'assets/audio/',
            'scenes': 'assets/scenes/'
        }
        
        self.logger.info("Resource manager initialized")
    
    def set_base_path(self, resource_type: str, path: str):
        """Set base path for a resource type"""
        self.base_paths[resource_type] = path
        self.logger.debug(f"Set base path for {resource_type}: {path}")
    
    def load_resource(self, resource_id: str, resource_type: str, filename: str) -> Any:
        """Load a resource and cache it"""
        if resource_id in self.resources:
            return self.resources[resource_id]
        
        # Construct full path
        base_path = self.base_paths.get(resource_type, '')
        full_path = os.path.join(base_path, filename)
        
        try:
            resource = self._load_resource_by_type(full_path, resource_type)
            if resource is not None:
                self.resources[resource_id] = resource
                self.resource_paths[resource_id] = full_path
                self.logger.info(f"Loaded resource: {resource_id} from {full_path}")
                return resource
            else:
                self.logger.error(f"Failed to load resource: {resource_id}")
                return None
        except Exception as e:
            self.logger.error(f"Error loading resource {resource_id}: {e}")
            return None
    
    def _load_resource_by_type(self, path: str, resource_type: str) -> Any:
        """Load resource based on type"""
        if not os.path.exists(path):
            self.logger.warning(f"Resource file not found: {path}")
            return None
        
        if resource_type == 'texture':
            return self._load_texture(path)
        elif resource_type == 'model':
            return self._load_model(path)
        elif resource_type == 'shader':
            return self._load_shader(path)
        elif resource_type == 'audio':
            return self._load_audio(path)
        else:
            # Generic file loading
            with open(path, 'r') as f:
                return f.read()
    
    def _load_texture(self, path: str) -> Any:
        """Load texture file"""
        try:
            from PIL import Image
            import numpy as np
            
            image = Image.open(path)
            image = image.convert('RGBA')
            image_data = np.array(image)
            
            return {
                'data': image_data,
                'width': image.width,
                'height': image.height,
                'format': 'RGBA'
            }
        except ImportError:
            self.logger.error("PIL not available for texture loading")
            return None
        except Exception as e:
            self.logger.error(f"Failed to load texture {path}: {e}")
            return None
    
    def _load_model(self, path: str) -> Any:
        """Load 3D model file"""
        from .model_loader import ModelLoader
        return ModelLoader.load_model(path)
    
    def _load_shader(self, path: str) -> str:
        """Load shader file"""
        with open(path, 'r') as f:
            return f.read()
    
    def _load_audio(self, path: str) -> Any:
        """Load audio file"""
        # This would use a library like pygame.mixer
        self.logger.warning("Audio loading not implemented yet")
        return None
    
    def get_resource(self, resource_id: str) -> Optional[Any]:
        """Get a cached resource"""
        return self.resources.get(resource_id)
    
    def unload_resource(self, resource_id: str):
        """Unload a resource from cache"""
        if resource_id in self.resources:
            del self.resources[resource_id]
            if resource_id in self.resource_paths:
                del self.resource_paths[resource_id]
            self.logger.debug(f"Unloaded resource: {resource_id}")
    
    def clear_cache(self):
        """Clear all cached resources"""
        self.resources.clear()
        self.resource_paths.clear()
        self.logger.info("Resource cache cleared")
    
    def get_memory_usage(self) -> Dict[str, int]:
        """Get memory usage statistics"""
        # This is a simplified implementation
        # In a real engine, you'd track actual memory usage
        return {
            'loaded_resources': len(self.resources),
            'estimated_mb': len(self.resources) * 0.1  # Rough estimate
        }
    
    def preload_resources(self, resource_list: list):
        """Preload a list of resources"""
        for resource_info in resource_list:
            resource_id = resource_info.get('id')
            resource_type = resource_info.get('type')
            filename = resource_info.get('filename')
            
            if resource_id and resource_type and filename:
                self.load_resource(resource_id, resource_type, filename)
    
    def resource_exists(self, resource_id: str) -> bool:
        """Check if a resource is loaded"""
        return resource_id in self.resources
