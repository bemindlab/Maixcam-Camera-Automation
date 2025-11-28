"""
Application Settings & Configuration
"""

import os
import json
from pathlib import Path
from typing import Any


class Settings:
    """Central configuration for the application"""

    # Camera settings
    CAMERA_WIDTH: int = 640
    CAMERA_HEIGHT: int = 480
    CAMERA_FPS: int = 30

    # Display settings
    DISPLAY_ENABLED: bool = True
    SHOW_FPS: bool = True
    SHOW_DEBUG_INFO: bool = True

    # Detection settings
    MODEL_PATH: str = "/root/models/yolov5s.mud"
    CONFIDENCE_THRESHOLD: float = 0.5
    NMS_THRESHOLD: float = 0.45
    MAX_DETECTIONS: int = 20

    # Target classes to detect (empty = all classes)
    TARGET_CLASSES: list[str] = []

    # Automation settings
    TRIGGER_COOLDOWN_MS: int = 1000  # Minimum time between triggers
    SAVE_DETECTIONS: bool = False
    SAVE_PATH: str = "/root/captures"

    # Event triggers
    TRIGGERS: dict = {
        "person": {
            "enabled": True,
            "action": "notify",
            "min_confidence": 0.6
        },
        "car": {
            "enabled": True,
            "action": "log",
            "min_confidence": 0.5
        }
    }

    # GPIO pins for automation
    GPIO_PINS: dict = {
        "led_status": 14,
        "relay_1": 15,
        "buzzer": 16
    }

    # Optional settings
    LOG_LEVEL: str = "INFO"
    LOG_FILE: str = "/root/maixcam-automation/app.log"
    VERBOSE: bool = False
    ENABLE_PROFILING: bool = False

    def __init__(self, config_path: str = None, load_env: bool = True):
        """
        Initialize settings

        Args:
            config_path: Optional path to JSON config file
            load_env: Whether to load from environment variables
        """
        # Load from environment variables first
        if load_env:
            self.load_from_env()

        # Then load from config file (overrides env vars)
        if config_path:
            self.load_from_file(config_path)
    
    def load_from_file(self, path: str) -> None:
        """Load settings from JSON file"""
        config_file = Path(path)
        if config_file.exists():
            with open(config_file, "r") as f:
                data = json.load(f)
                for key, value in data.items():
                    if hasattr(self, key.upper()):
                        setattr(self, key.upper(), value)
    
    def save_to_file(self, path: str) -> None:
        """Save current settings to JSON file"""
        data = {
            k.lower(): v for k, v in self.__class__.__dict__.items()
            if not k.startswith("_") and k.isupper()
        }
        with open(path, "w") as f:
            json.dump(data, f, indent=2)
    
    def load_from_env(self) -> None:
        """Load settings from environment variables"""
        # Helper function to parse environment variables
        def get_env(key: str, default: Any = None, var_type: type = str) -> Any:
            """Get environment variable with type conversion"""
            value = os.getenv(key)
            if value is None:
                return default

            # Type conversion
            if var_type == bool:
                return value.lower() in ('true', '1', 'yes', 'on')
            elif var_type == int:
                try:
                    return int(value)
                except ValueError:
                    return default
            elif var_type == float:
                try:
                    return float(value)
                except ValueError:
                    return default
            elif var_type == list:
                # Parse comma-separated list
                return [item.strip() for item in value.split(',') if item.strip()]
            elif var_type == dict:
                # Parse JSON dict
                try:
                    return json.loads(value)
                except json.JSONDecodeError:
                    return default
            else:
                return value

        # Load .env file if it exists (for local development)
        env_file = Path(__file__).parent.parent / '.env'
        if env_file.exists():
            self._load_env_file(env_file)

        # Camera settings
        self.CAMERA_WIDTH = get_env('CAMERA_WIDTH', self.CAMERA_WIDTH, int)
        self.CAMERA_HEIGHT = get_env('CAMERA_HEIGHT', self.CAMERA_HEIGHT, int)
        self.CAMERA_FPS = get_env('CAMERA_FPS', self.CAMERA_FPS, int)

        # Display settings
        self.DISPLAY_ENABLED = get_env('DISPLAY_ENABLED', self.DISPLAY_ENABLED, bool)
        self.SHOW_FPS = get_env('SHOW_FPS', self.SHOW_FPS, bool)
        self.SHOW_DEBUG_INFO = get_env('SHOW_DEBUG_INFO', self.SHOW_DEBUG_INFO, bool)

        # Detection settings
        self.MODEL_PATH = get_env('MODEL_PATH', self.MODEL_PATH, str)
        self.CONFIDENCE_THRESHOLD = get_env('CONFIDENCE_THRESHOLD', self.CONFIDENCE_THRESHOLD, float)
        self.NMS_THRESHOLD = get_env('NMS_THRESHOLD', self.NMS_THRESHOLD, float)
        self.MAX_DETECTIONS = get_env('MAX_DETECTIONS', self.MAX_DETECTIONS, int)
        self.TARGET_CLASSES = get_env('TARGET_CLASSES', self.TARGET_CLASSES, list)

        # Automation settings
        self.TRIGGER_COOLDOWN_MS = get_env('TRIGGER_COOLDOWN_MS', self.TRIGGER_COOLDOWN_MS, int)
        self.SAVE_DETECTIONS = get_env('SAVE_DETECTIONS', self.SAVE_DETECTIONS, bool)
        self.SAVE_PATH = get_env('SAVE_PATH', self.SAVE_PATH, str)

        # Event triggers (JSON format)
        self.TRIGGERS = get_env('TRIGGERS', self.TRIGGERS, dict)

        # GPIO pins (JSON format)
        self.GPIO_PINS = get_env('GPIO_PINS', self.GPIO_PINS, dict)

        # Optional settings
        self.LOG_LEVEL = get_env('LOG_LEVEL', self.LOG_LEVEL, str)
        self.LOG_FILE = get_env('LOG_FILE', self.LOG_FILE, str)
        self.VERBOSE = get_env('VERBOSE', self.VERBOSE, bool)
        self.ENABLE_PROFILING = get_env('ENABLE_PROFILING', self.ENABLE_PROFILING, bool)

    def _load_env_file(self, env_path: Path) -> None:
        """
        Load environment variables from .env file

        Args:
            env_path: Path to .env file
        """
        try:
            with open(env_path, 'r') as f:
                for line in f:
                    line = line.strip()
                    # Skip comments and empty lines
                    if not line or line.startswith('#'):
                        continue

                    # Parse KEY=VALUE
                    if '=' in line:
                        key, value = line.split('=', 1)
                        key = key.strip()
                        value = value.strip()

                        # Remove quotes if present
                        if value.startswith('"') and value.endswith('"'):
                            value = value[1:-1]
                        elif value.startswith("'") and value.endswith("'"):
                            value = value[1:-1]

                        # Set environment variable if not already set
                        if key and os.getenv(key) is None:
                            os.environ[key] = value

        except Exception as e:
            print(f"Warning: Failed to load .env file: {e}")

    def get_trigger(self, class_name: str) -> dict | None:
        """Get trigger config for a specific class"""
        return self.TRIGGERS.get(class_name)

    def get_env_info(self) -> dict:
        """Get information about environment configuration"""
        env_file = Path(__file__).parent.parent / '.env'
        return {
            "env_file_exists": env_file.exists(),
            "env_file_path": str(env_file),
            "loaded_from_env": hasattr(self, '_loaded_from_env'),
            "config_summary": {
                "camera": f"{self.CAMERA_WIDTH}x{self.CAMERA_HEIGHT} @ {self.CAMERA_FPS}fps",
                "model": self.MODEL_PATH,
                "confidence": self.CONFIDENCE_THRESHOLD,
                "target_classes": len(self.TARGET_CLASSES) if self.TARGET_CLASSES else "all",
                "triggers": len(self.TRIGGERS)
            }
        }
