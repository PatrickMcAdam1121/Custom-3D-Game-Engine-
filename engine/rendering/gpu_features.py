"""
GPU feature detection and optimization utilities
"""

from OpenGL.GL import *
import platform
from typing import Dict, List, Tuple
from ..utils.logger import Logger

class GPUFeatures:
    """GPU capability detection and optimization"""
    
    def __init__(self):
        self.logger = Logger()
        self.features = {}
        self.performance_profile = {}
        self.optimization_settings = {}
        
        # Detect GPU capabilities
        self._detect_gpu_features()
        self._analyze_performance_profile()
        self._configure_optimizations()
    
    def _detect_gpu_features(self):
        """Detect available GPU features"""
        try:
            # Basic GPU info
            self.features['vendor'] = glGetString(GL_VENDOR).decode()
            self.features['renderer'] = glGetString(GL_RENDERER).decode()
            self.features['version'] = glGetString(GL_VERSION).decode()
            self.features['glsl_version'] = glGetString(GL_SHADING_LANGUAGE_VERSION).decode()
            
            # OpenGL version
            major_version = glGetIntegerv(GL_MAJOR_VERSION)
            minor_version = glGetIntegerv(GL_MINOR_VERSION)
            self.features['opengl_version'] = (major_version, minor_version)
            
            # Extension support
            num_extensions = glGetIntegerv(GL_NUM_EXTENSIONS)
            extensions = []
            for i in range(num_extensions):
                ext = glGetStringi(GL_EXTENSIONS, i).decode()
                extensions.append(ext)
            self.features['extensions'] = extensions
            
            # Compute shader support
            self.features['compute_shaders'] = (major_version >= 4 and minor_version >= 3) or major_version > 4
            
            # Hardware limits
            self.features['max_texture_size'] = glGetIntegerv(GL_MAX_TEXTURE_SIZE)
            self.features['max_vertex_attribs'] = glGetIntegerv(GL_MAX_VERTEX_ATTRIBS)
            self.features['max_uniform_locations'] = glGetIntegerv(GL_MAX_UNIFORM_LOCATIONS)
            
            if self.features['compute_shaders']:
                self.features['max_compute_work_group_size'] = glGetIntegeri_v(GL_MAX_COMPUTE_WORK_GROUP_SIZE, 0)
                self.features['max_compute_work_group_invocations'] = glGetIntegerv(GL_MAX_COMPUTE_WORK_GROUP_INVOCATIONS)
            
            # Memory info (if available)
            if 'GL_NVX_gpu_memory_info' in extensions:
                self.features['dedicated_memory'] = glGetIntegerv(0x9047)  # GL_GPU_MEMORY_INFO_DEDICATED_VIDMEM_NVX
                self.features['available_memory'] = glGetIntegerv(0x9049)  # GL_GPU_MEMORY_INFO_CURRENT_AVAILABLE_VIDMEM_NVX
            elif 'GL_ATI_meminfo' in extensions:
                memory_info = glGetIntegerv(0x87FC)  # GL_VBO_FREE_MEMORY_ATI
                self.features['available_memory'] = memory_info
            
            self.logger.info(f"GPU detected: {self.features['vendor']} {self.features['renderer']}")
            self.logger.info(f"OpenGL {major_version}.{minor_version}, GLSL {self.features['glsl_version']}")
            
        except Exception as e:
            self.logger.error(f"Failed to detect GPU features: {e}")
    
    def _analyze_performance_profile(self):
        """Analyze GPU performance characteristics"""
        vendor = self.features.get('vendor', '').lower()
        renderer = self.features.get('renderer', '').lower()
        
        # Determine GPU tier based on vendor and model
        if 'nvidia' in vendor:
            self.performance_profile['vendor_type'] = 'nvidia'
            if any(x in renderer for x in ['rtx 40', 'rtx 30', 'gtx 16']):
                self.performance_profile['tier'] = 'high'
            elif any(x in renderer for x in ['rtx 20', 'gtx 10', 'gtx 9']):
                self.performance_profile['tier'] = 'medium'
            else:
                self.performance_profile['tier'] = 'low'
        elif 'amd' in vendor or 'ati' in vendor:
            self.performance_profile['vendor_type'] = 'amd'
            if any(x in renderer for x in ['rx 7000', 'rx 6000', 'rx 5000']):
                self.performance_profile['tier'] = 'high'
            elif any(x in renderer for x in ['rx 400', 'rx 500', 'vega']):
                self.performance_profile['tier'] = 'medium'
            else:
                self.performance_profile['tier'] = 'low'
        elif 'intel' in vendor:
            self.performance_profile['vendor_type'] = 'intel'
            if any(x in renderer for x in ['arc', 'xe']):
                self.performance_profile['tier'] = 'medium'
            else:
                self.performance_profile['tier'] = 'low'
        else:
            self.performance_profile['vendor_type'] = 'unknown'
            self.performance_profile['tier'] = 'low'
        
        # Determine optimal settings based on performance tier
        self.performance_profile['recommended_particles'] = {
            'high': 50000,
            'medium': 20000,
            'low': 5000
        }.get(self.performance_profile['tier'], 5000)
        
        self.performance_profile['recommended_physics_objects'] = {
            'high': 2000,
            'medium': 1000,
            'low': 500
        }.get(self.performance_profile['tier'], 500)
        
        self.performance_profile['enable_advanced_features'] = self.performance_profile['tier'] in ['high', 'medium']
    
    def _configure_optimizations(self):
        """Configure optimizations based on GPU capabilities"""
        tier = self.performance_profile.get('tier', 'low')
        compute_available = self.features.get('compute_shaders', False)
        
        # Compute shader optimizations
        self.optimization_settings['use_compute_shaders'] = compute_available
        self.optimization_settings['compute_work_group_size'] = {
            'high': 256,
            'medium': 128,
            'low': 64
        }.get(tier, 64) if compute_available else 0
        
        # Rendering optimizations
        self.optimization_settings['enable_instancing'] = tier in ['high', 'medium']
        self.optimization_settings['enable_frustum_culling'] = True
        self.optimization_settings['enable_occlusion_culling'] = tier == 'high'
        self.optimization_settings['enable_multi_draw_indirect'] = tier == 'high' and compute_available
        
        # Texture and buffer optimizations
        self.optimization_settings['texture_compression'] = True
        self.optimization_settings['buffer_streaming'] = tier in ['high', 'medium']
        self.optimization_settings['persistent_mapping'] = tier == 'high'
        
        # Post-processing optimizations
        self.optimization_settings['enable_bloom'] = tier in ['high', 'medium']
        self.optimization_settings['enable_ssao'] = tier == 'high'
        self.optimization_settings['enable_temporal_effects'] = tier == 'high'
        
        # Performance monitoring
        self.optimization_settings['enable_gpu_profiling'] = True
        self.optimization_settings['adaptive_quality'] = tier != 'high'
    
    def get_optimal_particle_count(self) -> int:
        """Get optimal particle count for this GPU"""
        return self.performance_profile.get('recommended_particles', 5000)
    
    def get_optimal_physics_objects(self) -> int:
        """Get optimal physics object count for this GPU"""
        return self.performance_profile.get('recommended_physics_objects', 500)
    
    def should_use_compute_shaders(self) -> bool:
        """Check if compute shaders should be used"""
        return self.optimization_settings.get('use_compute_shaders', False)
    
    def get_compute_work_group_size(self) -> int:
        """Get optimal compute work group size"""
        return self.optimization_settings.get('compute_work_group_size', 64)
    
    def should_enable_feature(self, feature_name: str) -> bool:
        """Check if a specific feature should be enabled"""
        return self.optimization_settings.get(f'enable_{feature_name}', False)
    
    def get_performance_tier(self) -> str:
        """Get GPU performance tier"""
        return self.performance_profile.get('tier', 'low')
    
    def get_vendor_optimizations(self) -> Dict:
        """Get vendor-specific optimizations"""
        vendor = self.performance_profile.get('vendor_type', 'unknown')
        
        if vendor == 'nvidia':
            return {
                'prefer_unified_memory': True,
                'optimal_thread_group_size': 32,
                'prefer_texture_arrays': True
            }
        elif vendor == 'amd':
            return {
                'prefer_wave_size_64': True,
                'optimal_thread_group_size': 64,
                'prefer_compute_for_post_process': True
            }
        elif vendor == 'intel':
            return {
                'conservative_memory_usage': True,
                'optimal_thread_group_size': 16,
                'prefer_smaller_textures': True
            }
        else:
            return {
                'conservative_settings': True,
                'optimal_thread_group_size': 32
            }
    
    def print_gpu_info(self):
        """Print detailed GPU information"""
        print("\n=== GPU Information ===")
        print(f"Vendor: {self.features.get('vendor', 'Unknown')}")
        print(f"Renderer: {self.features.get('renderer', 'Unknown')}")
        print(f"OpenGL Version: {self.features.get('opengl_version', 'Unknown')}")
        print(f"GLSL Version: {self.features.get('glsl_version', 'Unknown')}")
        print(f"Performance Tier: {self.performance_profile.get('tier', 'Unknown')}")
        print(f"Compute Shaders: {'Supported' if self.features.get('compute_shaders') else 'Not Supported'}")
        
        if 'dedicated_memory' in self.features:
            print(f"Dedicated Memory: {self.features['dedicated_memory'] // 1024} MB")
        if 'available_memory' in self.features:
            print(f"Available Memory: {self.features['available_memory'] // 1024} MB")
        
        print(f"\n=== Optimization Settings ===")
        for key, value in self.optimization_settings.items():
            print(f"{key}: {value}")
        
        print(f"\n=== Performance Recommendations ===")
        print(f"Max Particles: {self.get_optimal_particle_count()}")
        print(f"Max Physics Objects: {self.get_optimal_physics_objects()}")
        print(f"Work Group Size: {self.get_compute_work_group_size()}")
    
    def get_feature_report(self) -> Dict:
        """Get comprehensive feature report"""
        return {
            'gpu_info': self.features,
            'performance_profile': self.performance_profile,
            'optimization_settings': self.optimization_settings,
            'recommendations': {
                'max_particles': self.get_optimal_particle_count(),
                'max_physics_objects': self.get_optimal_physics_objects(),
                'compute_work_group_size': self.get_compute_work_group_size(),
                'vendor_optimizations': self.get_vendor_optimizations()
            }
        }