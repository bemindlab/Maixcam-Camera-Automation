# CLAUDE.md

This file provides guidance to Claude Code (claude.ai/code) when working with code in this repository.

## Project Overview

MaixCAM Pro Camera Automation & Recognition is a modular framework for building camera automation and object recognition applications on MaixCAM Pro hardware. The application runs on embedded MaixCAM Pro devices using MaixPy (a Python framework for AI vision on embedded systems).

**Target Platform**: MaixCAM Pro embedded device (not standard desktop/server Python)
**Framework**: MaixPy (imports from `maix` package)
**Deployment**: SSH upload to device at `/root/maixcam-automation`

## Development Workflow

### Running the Application

**On MaixCAM Pro device**:
```bash
cd /root/maixcam-automation
python main.py
```

**Via MaixPy IDE**:
- Open `main.py` in MaixPy IDE
- Click Run

### Uploading Changes to Device

```bash
# Upload entire project
scp -r maixcam-automation root@<device-ip>:/root/

# Upload single file
scp path/to/file.py root@<device-ip>:/root/maixcam-automation/path/to/file.py
```

### SSH Access

```bash
ssh root@<device-ip>
```

## Architecture

### Core Pipeline (main.py)

The application follows a synchronous pipeline architecture with four main components:

```
Camera → Detector → EventHandler → Display
```

**Main Loop Flow**:
1. `CameraManager.read()` - Capture frame from camera
2. `ObjectDetector.detect(frame)` - Run YOLOv5 detection
3. `EventHandler.process(detections)` - Execute triggers/actions
4. `DisplayManager.render(frame, detections, actions)` - Render overlay & show

Loop exits when `app.need_exit()` returns True (MaixPy framework signal).

### Component Responsibilities

**CameraManager** (`src/camera_manager.py`):
- Wraps MaixPy `camera.Camera` API
- Manages frame capture lifecycle
- Provides exposure/gain controls
- Maintains `_last_frame` reference for saving

**ObjectDetector** (`src/detector.py`):
- Wraps MaixPy `nn.YOLOv5` model
- Returns list of `Detection` dataclass objects
- Filters by `TARGET_CLASSES` if configured
- Applies confidence and NMS thresholds

**EventHandler** (`src/event_handler.py`):
- Implements trigger-based automation
- Maintains per-class `TriggerState` with cooldown tracking
- Executes actions via extensible handler registry: `_action_handlers`
- Built-in actions: `notify`, `log`, `save`, `gpio`

**DisplayManager** (`src/display_manager.py`):
- Renders detection boxes and labels on frames
- Shows FPS via internal `FPSCounter`
- Draws debug info and action notifications
- Uses MaixPy `display.Display()` API

**Settings** (`config/settings.py`):
- Centralized configuration as class attributes
- Supports JSON config file loading/saving
- `get_trigger(class_name)` provides per-class automation config

### Key Data Structures

**Detection** (dataclass):
```python
class_id: int
class_name: str
confidence: float
x, y, width, height: int  # Bounding box
# Properties: center, area, bbox
```

**TriggerState** (dataclass):
```python
last_triggered: float  # milliseconds
trigger_count: int
active: bool
```

**Trigger Configuration** (in Settings.TRIGGERS):
```python
{
    "class_name": {
        "enabled": bool,
        "action": str,  # "notify", "log", "save", "gpio"
        "min_confidence": float,
        # Optional action-specific fields
        "gpio_pin": str,  # for gpio action
        "pin": str,       # for gpio action
        "value": int,     # for gpio action
        "duration": float # for gpio action
    }
}
```

## MaixPy Platform Constraints

### Import Restrictions

**ONLY use MaixPy modules on device**:
- `from maix import camera, display, image, nn, app, gpio`
- Standard library: `time`, `json`, `pathlib`, `dataclasses`

**DO NOT import** (not available on MaixPy):
- OpenCV (`cv2`)
- NumPy (`numpy`)
- PIL/Pillow
- PyTorch/TensorFlow
- Most standard desktop Python packages

### Image Handling

Use MaixPy `image.Image` objects (not NumPy arrays):
```python
frame: image.Image = camera.read()
frame.draw_rect(x, y, w, h, color=(0,255,0))
frame.draw_string(x, y, "text", color=(255,255,255))
frame.save("/path/to/image.jpg")
```

### Model Format

Models must be in `.mud` format (MaixHub optimized format):
- Train on [MaixHub](https://maixhub.com/)
- Export as `.mud`
- Place in `/root/models/` on device

YOLOv5 is the primary supported architecture via `nn.YOLOv5(model=path)`.

## Configuration

All configuration is in `config/settings.py` as class attributes. Key settings:

**Detection**:
- `MODEL_PATH`: Path to `.mud` model file
- `CONFIDENCE_THRESHOLD`: Global confidence threshold
- `TARGET_CLASSES`: List of class names to detect (empty = all)

**Triggers**:
- `TRIGGERS`: Dict mapping class names to trigger configs
- `TRIGGER_COOLDOWN_MS`: Minimum time between same trigger

**GPIO**:
- `GPIO_PINS`: Dict mapping logical names to pin numbers
- Pins must be initialized in `EventHandler._init_gpio()`

## Extending the Framework

### Adding Custom Actions

1. Define handler method in `EventHandler`:
```python
def _action_custom(self, detection: Detection, config: dict) -> bool:
    """Custom action handler"""
    # Implementation
    return True
```

2. Register in `EventHandler.__init__`:
```python
self._action_handlers["custom"] = self._action_custom
```

3. Use in `Settings.TRIGGERS`:
```python
TRIGGERS = {
    "person": {
        "enabled": True,
        "action": "custom",
        "min_confidence": 0.6
    }
}
```

### Adding New Detectors

Create a new class in `src/` following this pattern:
```python
from maix import nn, image
from config.settings import Settings

class CustomDetector:
    def __init__(self, settings: Settings):
        self._settings = settings
        self._model = nn.SomeModel(...)  # Use MaixPy nn module

    def detect(self, frame: image.Image) -> list[Detection]:
        # Return list of Detection objects
        pass
```

Integrate in `main.py` by instantiating alongside or replacing `ObjectDetector`.

### Frame Saving in Actions

The `_action_save` method is a placeholder. To actually save frames:
- Pass current frame to `EventHandler.process(detections, frame=frame)`
- Modify signature: `def process(self, detections: list[Detection], frame: image.Image = None)`
- Use `CameraManager.save_frame()` in `_action_save`

## Common Patterns

### Accessing Current Frame in EventHandler

Currently `EventHandler` doesn't have access to the current frame. To add frame access:

1. Modify `process()` signature:
```python
def process(self, detections: list[Detection], frame: image.Image = None) -> list[str]:
```

2. Store frame reference:
```python
self._current_frame = frame
```

3. Use in action handlers:
```python
def _action_save(self, detection: Detection, config: dict) -> bool:
    if self._current_frame:
        timestamp = time.strftime("%Y%m%d_%H%M%S")
        path = f"{self.settings.SAVE_PATH}/{detection.class_name}_{timestamp}.jpg"
        self._current_frame.save(path)
        return True
    return False
```

4. Update main.py:
```python
actions = event_handler.process(detections, frame=frame)
```

### Dynamic Model Switching

Use `ObjectDetector.load_model(path)`:
```python
if detector.load_model("/root/models/custom_model.mud"):
    print("Model switched successfully")
```

### Runtime Configuration Changes

```python
# Modify settings at runtime
settings.CONFIDENCE_THRESHOLD = 0.7
settings.TRIGGERS["person"]["min_confidence"] = 0.8

# Persist changes
settings.save_to_file("/root/config.json")

# Load from file
settings.load_from_file("/root/config.json")
```

## File Structure

```
maixcam-automation/
├── main.py                      # Entry point with main loop
├── config/
│   └── settings.py              # Central configuration
├── src/
│   ├── camera_manager.py        # Camera abstraction
│   ├── detector.py              # AI detection (Detection dataclass)
│   ├── event_handler.py         # Trigger system (TriggerState)
│   ├── display_manager.py       # Rendering (FPSCounter)
│   └── utils.py                 # Utilities
├── models/                      # .mud model files
└── captures/                    # Saved frames and logs
```

## Important Notes

- **No async/await**: MaixPy uses synchronous execution model
- **No multithreading**: Single-threaded application
- **Limited memory**: Embedded device - avoid large in-memory buffers
- **GPIO cleanup**: Currently not implemented - add `_gpio.gpio_close()` in cleanup if needed
- **Model compatibility**: Only YOLOv5 `.mud` models currently supported
- **Display requirement**: `DISPLAY_ENABLED=False` if running headless
- **Error handling**: Print statements are the primary logging mechanism on device
