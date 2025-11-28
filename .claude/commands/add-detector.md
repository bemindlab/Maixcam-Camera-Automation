---
description: Add a new detector module (face, QR code, custom model)
---

Create a new detector class for additional detection capabilities.

Steps:
1. Ask the user for:
   - Detector type (e.g., "face", "qrcode", "custom")
   - Model path or configuration requirements
   - Expected detection output format

2. Create new file `src/{name}_detector.py` with the detector class:
   ```python
   """
   {Name} Detector - {Description}
   """

   from maix import nn, image
   from config.settings import Settings
   from src.detector import Detection

   class {Name}Detector:
       """Handles {name} detection"""

       def __init__(self, settings: Settings):
           self._settings = settings
           # Initialize model/detector
           self._model = None
           self._load_model()

       def _load_model(self) -> None:
           """Load detection model"""
           # Model initialization logic
           pass

       def detect(self, frame: image.Image) -> list[Detection]:
           """
           Run {name} detection on frame

           Args:
               frame: Input image frame

           Returns:
               list[Detection]: Detected objects
           """
           if frame is None:
               return []

           results = []
           try:
               # Detection logic
               # Convert results to Detection objects
               pass
           except Exception as e:
               print(f"{Name} detection error: {e}")

           return results
   ```

3. Add configuration to `config/settings.py`:
   ```python
   # {Name} detector settings
   {NAME}_ENABLED: bool = False
   {NAME}_MODEL_PATH: str = "/root/models/{name}_model.mud"
   {NAME}_CONFIDENCE: float = 0.5
   ```

4. Update main.py to optionally include the new detector:
   ```python
   from src.{name}_detector import {Name}Detector

   # In main():
   if settings.{NAME}_ENABLED:
       {name}_detector = {Name}Detector(settings)
       {name}_detections = {name}_detector.detect(frame)
       # Merge or process separately
   ```

5. Update README.md with detector usage example

6. Add docstrings and comments explaining the detector's purpose and usage
