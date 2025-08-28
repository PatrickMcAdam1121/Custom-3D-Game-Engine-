"""
Logging system for the engine
"""

import logging
import sys
from datetime import datetime
from typing import Optional

class Logger:
    """Engine logging system"""
    
    _instance: Optional['Logger'] = None
    _initialized = False
    
    def __new__(cls):
        """Singleton pattern for logger"""
        if cls._instance is None:
            cls._instance = super().__new__(cls)
        return cls._instance
    
    def __init__(self):
        if not Logger._initialized:
            self._setup_logging()
            Logger._initialized = True
    
    def _setup_logging(self):
        """Set up the logging configuration"""
        # Create logger
        self.logger = logging.getLogger('GameEngine')
        self.logger.setLevel(logging.DEBUG)
        
        # Clear any existing handlers
        self.logger.handlers.clear()
        
        # Create console handler
        console_handler = logging.StreamHandler(sys.stdout)
        console_handler.setLevel(logging.INFO)
        
        # Create file handler
        file_handler = logging.FileHandler('engine.log', mode='a')
        file_handler.setLevel(logging.DEBUG)
        
        # Create formatters
        console_formatter = logging.Formatter(
            '%(asctime)s [%(levelname)s] %(message)s',
            datefmt='%H:%M:%S'
        )
        
        file_formatter = logging.Formatter(
            '%(asctime)s [%(levelname)s] %(name)s: %(message)s',
            datefmt='%Y-%m-%d %H:%M:%S'
        )
        
        # Add formatters to handlers
        console_handler.setFormatter(console_formatter)
        file_handler.setFormatter(file_formatter)
        
        # Add handlers to logger
        self.logger.addHandler(console_handler)
        self.logger.addHandler(file_handler)
        
        # Log startup message
        self.logger.info("=" * 50)
        self.logger.info("Game Engine Logger Initialized")
        self.logger.info(f"Session started: {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}")
        self.logger.info("=" * 50)
    
    def debug(self, message: str):
        """Log debug message"""
        self.logger.debug(message)
    
    def info(self, message: str):
        """Log info message"""
        self.logger.info(message)
    
    def warning(self, message: str):
        """Log warning message"""
        self.logger.warning(message)
    
    def error(self, message: str):
        """Log error message"""
        self.logger.error(message)
    
    def critical(self, message: str):
        """Log critical message"""
        self.logger.critical(message)
    
    def set_level(self, level: str):
        """Set logging level"""
        level_map = {
            'DEBUG': logging.DEBUG,
            'INFO': logging.INFO,
            'WARNING': logging.WARNING,
            'ERROR': logging.ERROR,
            'CRITICAL': logging.CRITICAL
        }
        
        if level.upper() in level_map:
            self.logger.setLevel(level_map[level.upper()])
            self.info(f"Logging level set to {level.upper()}")
        else:
            self.warning(f"Invalid logging level: {level}")
    
    def log_performance(self, operation: str, duration: float):
        """Log performance metrics"""
        self.debug(f"Performance: {operation} took {duration:.4f}s")
    
    def log_fps(self, fps: float):
        """Log FPS information"""
        if fps < 30:
            self.warning(f"Low FPS: {fps:.1f}")
        else:
            self.debug(f"FPS: {fps:.1f}")
    
    def log_memory_usage(self, usage_mb: float):
        """Log memory usage"""
        if usage_mb > 1000:  # More than 1GB
            self.warning(f"High memory usage: {usage_mb:.1f}MB")
        else:
            self.debug(f"Memory usage: {usage_mb:.1f}MB")
    
    def log_system_info(self, info: dict):
        """Log system information"""
        self.info("System Information:")
        for key, value in info.items():
            self.info(f"  {key}: {value}")
    
    def flush(self):
        """Flush all log handlers"""
        for handler in self.logger.handlers:
            handler.flush()
