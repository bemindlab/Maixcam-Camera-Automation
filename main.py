"""
MaixCAM Pro - Camera Automation & Recognition
Main entry point
"""

from maix import app
from src.camera_manager import CameraManager
from src.detector import ObjectDetector
from src.display_manager import DisplayManager
from src.event_handler import EventHandler
from config.settings import Settings


def main():
    settings = Settings()
    
    # Initialize components
    camera = CameraManager(settings)
    detector = ObjectDetector(settings)
    display = DisplayManager(settings)
    event_handler = EventHandler(settings)
    
    print("MaixCAM Automation Started")
    print(f"Model: {settings.MODEL_PATH}")
    print(f"Confidence Threshold: {settings.CONFIDENCE_THRESHOLD}")
    
    while not app.need_exit():
        # Capture frame
        frame = camera.read()
        if frame is None:
            continue
        
        # Run detection
        detections = detector.detect(frame)
        
        # Handle events based on detections
        actions = event_handler.process(detections)
        
        # Draw results and show
        display.render(frame, detections, actions)
    
    # Cleanup
    camera.release()
    print("Application stopped")


if __name__ == "__main__":
    main()
