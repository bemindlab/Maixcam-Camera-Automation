"""
Application Settings & Configuration
"""

import json
from pathlib import Path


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
    
    def __init__(self, config_path: str = None):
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
    
    def get_trigger(self, class_name: str) -> dict | None:
        """Get trigger config for a specific class"""
        return self.TRIGGERS.get(class_name)
