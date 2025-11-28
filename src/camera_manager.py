"""
Camera Manager - Handles camera capture and frame processing
"""

from maix import camera, image
from config.settings import Settings


class CameraManager:
    """Manages camera capture operations"""
    
    def __init__(self, settings: Settings):
        self.settings = settings
        self._camera = camera.Camera(
            width=settings.CAMERA_WIDTH,
            height=settings.CAMERA_HEIGHT,
            fps=settings.CAMERA_FPS
        )
        self._last_frame: image.Image | None = None
    
    def read(self) -> image.Image | None:
        """Capture a frame from camera"""
        try:
            self._last_frame = self._camera.read()
            return self._last_frame
        except Exception as e:
            print(f"Camera read error: {e}")
            return None
    
    def get_last_frame(self) -> image.Image | None:
        """Get the last captured frame without new capture"""
        return self._last_frame
    
    def save_frame(self, path: str, frame: image.Image = None) -> bool:
        """Save frame to file"""
        try:
            target = frame or self._last_frame
            if target:
                target.save(path)
                return True
            return False
        except Exception as e:
            print(f"Save frame error: {e}")
            return False
    
    def set_exposure(self, value: int) -> None:
        """Set camera exposure"""
        self._camera.exposure(value)
    
    def set_gain(self, value: int) -> None:
        """Set camera gain"""
        self._camera.gain(value)
    
    def release(self) -> None:
        """Release camera resources"""
        if self._camera:
            del self._camera
            self._camera = None
