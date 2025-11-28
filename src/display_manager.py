"""
Display Manager - Handles rendering and display output
"""

import time
from maix import display, image
from config.settings import Settings
from src.detector import Detection


class DisplayManager:
    """Manages display output and rendering"""
    
    # Colors (RGB)
    COLOR_BOX = (0, 255, 0)
    COLOR_TEXT = (255, 255, 255)
    COLOR_ALERT = (255, 0, 0)
    COLOR_INFO = (0, 255, 255)
    
    def __init__(self, settings: Settings):
        self.settings = settings
        self._display = display.Display() if settings.DISPLAY_ENABLED else None
        self._fps_counter = FPSCounter()
    
    def render(
        self,
        frame: image.Image,
        detections: list[Detection],
        actions: list[str] = None
    ) -> None:
        """Render frame with detections and show on display"""
        if not self._display or frame is None:
            return
        
        # Draw detection boxes
        for det in detections:
            self._draw_detection(frame, det)
        
        # Draw FPS if enabled
        if self.settings.SHOW_FPS:
            fps = self._fps_counter.update()
            frame.draw_string(10, 10, f"FPS: {fps:.1f}", color=self.COLOR_INFO)
        
        # Draw debug info
        if self.settings.SHOW_DEBUG_INFO:
            info_y = 35
            frame.draw_string(
                10, info_y,
                f"Objects: {len(detections)}",
                color=self.COLOR_INFO
            )
            
            # Show active actions
            if actions:
                info_y += 25
                for action in actions[:3]:  # Show max 3 actions
                    frame.draw_string(10, info_y, f">> {action}", color=self.COLOR_ALERT)
                    info_y += 20
        
        # Update display
        self._display.show(frame)
    
    def _draw_detection(self, frame: image.Image, detection: Detection) -> None:
        """Draw a single detection box with label"""
        x, y, w, h = detection.bbox
        
        # Choose color based on confidence
        color = self.COLOR_ALERT if detection.confidence > 0.8 else self.COLOR_BOX
        
        # Draw bounding box
        frame.draw_rect(x, y, w, h, color=color, thickness=2)
        
        # Draw label background
        label = f"{detection.class_name} {detection.confidence:.0%}"
        frame.draw_string(x, y - 20, label, color=self.COLOR_TEXT)
    
    def show_message(self, frame: image.Image, message: str, position: str = "center") -> None:
        """Show a message overlay on frame"""
        if frame is None:
            return
        
        if position == "center":
            x = self.settings.CAMERA_WIDTH // 2 - len(message) * 5
            y = self.settings.CAMERA_HEIGHT // 2
        elif position == "top":
            x, y = 10, 30
        else:  # bottom
            x = 10
            y = self.settings.CAMERA_HEIGHT - 30
        
        frame.draw_string(x, y, message, color=self.COLOR_ALERT)
    
    def is_enabled(self) -> bool:
        return self._display is not None


class FPSCounter:
    """Simple FPS counter"""
    
    def __init__(self, avg_frames: int = 30):
        self._times: list[float] = []
        self._avg_frames = avg_frames
    
    def update(self) -> float:
        """Update and return current FPS"""
        now = time.time()
        self._times.append(now)
        
        # Keep only recent frames
        if len(self._times) > self._avg_frames:
            self._times = self._times[-self._avg_frames:]
        
        if len(self._times) < 2:
            return 0.0
        
        elapsed = self._times[-1] - self._times[0]
        if elapsed <= 0:
            return 0.0
        
        return (len(self._times) - 1) / elapsed
