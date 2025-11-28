"""
Object Detector - AI-powered object detection
"""

from dataclasses import dataclass
from maix import nn, image
from config.settings import Settings


@dataclass
class Detection:
    """Represents a single detection result"""
    class_id: int
    class_name: str
    confidence: float
    x: int
    y: int
    width: int
    height: int
    
    @property
    def center(self) -> tuple[int, int]:
        return (self.x + self.width // 2, self.y + self.height // 2)
    
    @property
    def area(self) -> int:
        return self.width * self.height
    
    @property
    def bbox(self) -> tuple[int, int, int, int]:
        return (self.x, self.y, self.width, self.height)


class ObjectDetector:
    """Handles object detection using neural network models"""
    
    def __init__(self, settings: Settings):
        self.settings = settings
        self._model = nn.YOLOv5(model=settings.MODEL_PATH)
        self._class_names = self._model.labels if hasattr(self._model, 'labels') else []
    
    def detect(self, frame: image.Image) -> list[Detection]:
        """Run detection on frame and return list of detections"""
        if frame is None:
            return []
        
        results = []
        
        try:
            objects = self._model.detect(
                frame,
                conf_th=self.settings.CONFIDENCE_THRESHOLD,
                nms_th=self.settings.NMS_THRESHOLD
            )
            
            for obj in objects[:self.settings.MAX_DETECTIONS]:
                class_name = self._get_class_name(obj.class_id)
                
                # Filter by target classes if specified
                if self.settings.TARGET_CLASSES:
                    if class_name not in self.settings.TARGET_CLASSES:
                        continue
                
                detection = Detection(
                    class_id=obj.class_id,
                    class_name=class_name,
                    confidence=obj.score,
                    x=obj.x,
                    y=obj.y,
                    width=obj.w,
                    height=obj.h
                )
                results.append(detection)
                
        except Exception as e:
            print(f"Detection error: {e}")
        
        return results
    
    def _get_class_name(self, class_id: int) -> str:
        """Get class name from class ID"""
        if 0 <= class_id < len(self._class_names):
            return self._class_names[class_id]
        return f"class_{class_id}"
    
    @property
    def class_names(self) -> list[str]:
        """Get list of all class names"""
        return self._class_names
    
    def load_model(self, model_path: str) -> bool:
        """Load a different model"""
        try:
            self._model = nn.YOLOv5(model=model_path)
            self._class_names = self._model.labels if hasattr(self._model, 'labels') else []
            return True
        except Exception as e:
            print(f"Model load error: {e}")
            return False
