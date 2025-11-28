# MaixCAM Pro - Camera Automation & Recognition

> A modular framework for building camera automation and object recognition applications on MaixCAM Pro

[![License: MIT](https://img.shields.io/badge/License-MIT-yellow.svg)](https://opensource.org/licenses/MIT)
[![Python](https://img.shields.io/badge/Python-3.x-blue.svg)](https://www.python.org/)
[![Platform](https://img.shields.io/badge/Platform-MaixCAM%20Pro-green.svg)](https://wiki.sipeed.com/hardware/en/maixcam/)

## Table of Contents

- [Features](#features)
- [Project Structure](#project-structure)
- [Prerequisites](#prerequisites)
- [Installation](#installation)
- [Quick Start](#quick-start)
- [Configuration](#configuration)
  - [Camera Settings](#camera-settings)
  - [Detection Settings](#detection-settings)
  - [Automation Triggers](#automation-triggers)
  - [GPIO Configuration](#gpio-configuration)
- [Custom Models](#custom-models)
- [Extending the Framework](#extending-the-framework)
- [API Reference](#api-reference)
- [Examples](#examples)
- [Troubleshooting](#troubleshooting)
- [Contributing](#contributing)
- [License](#license)

## Features

- **Real-time Object Detection**: YOLOv5-based detection with customizable confidence thresholds
- **Modular Architecture**: Clean separation of camera, detection, display, and event handling
- **Flexible Automation**: Trigger-based actions (notify, log, save, GPIO control)
- **Custom Model Support**: Easy integration with MaixHub-trained models
- **GPIO Integration**: Control external hardware based on detection events
- **Display Management**: Real-time visualization with bounding boxes and labels
- **Event Statistics**: Track and monitor detection events

## Project Structure

```
maixcam-automation/
├── main.py                 # Application entry point
├── config/
│   ├── __init__.py
│   └── settings.py         # Configuration management
├── src/
│   ├── __init__.py
│   ├── camera_manager.py   # Camera capture handling
│   ├── detector.py         # AI object detection
│   ├── display_manager.py  # Display rendering
│   ├── event_handler.py    # Automation triggers
│   └── utils.py            # Utility functions
├── models/                 # Custom trained models
└── captures/               # Saved images/logs
```

## Prerequisites

- **Hardware**: MaixCAM Pro device
- **Software**: MaixPy IDE or SSH access to device
- **Network**: Device accessible via SSH (for file transfer)

## Installation

### 1. Clone or Download

```bash
git clone https://github.com/yourusername/maixcam-automation.git
cd maixcam-automation
```

### 2. Upload to MaixCAM Pro

Copy the entire project folder to your device:

```bash
scp -r maixcam-automation root@<device-ip>:/root/
```

Replace `<device-ip>` with your MaixCAM Pro's IP address.

### 3. SSH into Device

```bash
ssh root@<device-ip>
```

## Quick Start

### Run the Application

```bash
cd /root/maixcam-automation
python main.py
```

**Alternative**: Use MaixPy IDE to open and run `main.py`.

The application will:
1. Initialize the camera
2. Load the detection model
3. Start processing frames in real-time
4. Display detections on screen
5. Execute configured automation triggers

## Configuration

The application supports multiple configuration methods:

### Using Environment Variables (Recommended)

1. Copy the example environment file:
   ```bash
   cp .env.example .env
   ```

2. Edit `.env` with your settings:
   ```bash
   CAMERA_WIDTH=640
   CAMERA_HEIGHT=480
   MODEL_PATH=/root/models/yolov5s.mud
   CONFIDENCE_THRESHOLD=0.5
   TARGET_CLASSES=person,car
   ```

3. Run the application (automatically loads `.env`):
   ```bash
   python main.py
   ```

See [Environment Configuration Guide](docs/ENVIRONMENT_CONFIGURATION.md) for detailed documentation.

### Using settings.py

Alternatively, edit `config/settings.py` directly:

```python
# Camera Settings
CAMERA_WIDTH = 640
CAMERA_HEIGHT = 480
CAMERA_FPS = 30

# Detection Settings
MODEL_PATH = "/root/models/yolov5s.mud"
CONFIDENCE_THRESHOLD = 0.5
TARGET_CLASSES = ["person", "car"]  # Empty list = detect all classes
```

### Automation Triggers

Define actions to execute when specific objects are detected:

```python
TRIGGERS = {
    "person": {
        "enabled": True,
        "action": "notify",      # Options: notify, log, save, gpio
        "min_confidence": 0.6
    },
    "car": {
        "enabled": True,
        "action": "gpio",
        "min_confidence": 0.7,
        "gpio_pin": "relay_1"
    }
}
```

**Available Actions**:
- `notify` - Display notification on screen
- `log` - Save event to log file
- `save` - Capture and save frame
- `gpio` - Toggle GPIO pin

### GPIO Configuration

```python
GPIO_PINS = {
    "led_status": 14,
    "relay_1": 15,
    "buzzer": 16
}
```

## Custom Models

### Using MaixHub

1. Visit [MaixHub](https://maixhub.com/)
2. Create and train your custom model
3. Export as `.mud` format
4. Upload to device:
   ```bash
   scp your_model.mud root@<device-ip>:/root/models/
   ```
5. Update `MODEL_PATH` in `config/settings.py`:
   ```python
   MODEL_PATH = "/root/models/your_model.mud"
   ```

### Supported Model Formats

- `.mud` - MaixHub optimized models
- YOLOv5 variants

## Extending the Framework

### Adding Custom Actions

Add new action handlers in `src/event_handler.py`:

```python
def _action_custom(self, detection: Detection, config: dict) -> bool:
    """Custom action handler"""
    print(f"Custom action for {detection.class_name}")
    # Your custom logic here
    return True

# Register in __init__
self._action_handlers["custom"] = self._action_custom
```

Then use in triggers:

```python
TRIGGERS = {
    "person": {
        "enabled": True,
        "action": "custom",
        "min_confidence": 0.6
    }
}
```

### Adding New Detection Types

Create a new detector in `src/`:

```python
from config.settings import Settings

class FaceDetector:
    def __init__(self, settings: Settings):
        self._model = nn.FaceDetector(...)

    def detect(self, frame) -> list[Detection]:
        """Run face detection on frame"""
        results = self._model.detect(frame)
        # Process and return detections
        return detections
```

Integrate in `main.py`:

```python
from src.face_detector import FaceDetector

face_detector = FaceDetector(settings)
faces = face_detector.detect(frame)
```

## API Reference

### CameraManager

```python
camera = CameraManager(settings)
```

**Methods**:
- `read()` → `frame` - Capture current frame
- `save_frame(path: str)` → `bool` - Save frame to file
- `set_exposure(value: int)` → `None` - Adjust exposure level
- `release()` → `None` - Cleanup and release resources

### ObjectDetector

```python
detector = ObjectDetector(settings)
```

**Methods**:
- `detect(frame)` → `list[Detection]` - Run detection on frame
- `load_model(path: str)` → `bool` - Load different model
- `class_names` → `list[str]` - Get available detection classes

### DisplayManager

```python
display = DisplayManager(settings)
```

**Methods**:
- `render(frame, detections, actions)` → `frame` - Render frame with overlays
- `show_message(frame, text: str)` → `frame` - Display text overlay

### EventHandler

```python
handler = EventHandler(settings)
```

**Methods**:
- `process(detections: list[Detection])` → `list[Action]` - Process and execute triggers
- `get_stats()` → `dict` - Get trigger statistics
- `reset_stats()` → `None` - Clear statistics

## Examples

### Example 1: Simple Person Detection

```python
# config/settings.py
TARGET_CLASSES = ["person"]
TRIGGERS = {
    "person": {
        "enabled": True,
        "action": "notify",
        "min_confidence": 0.7
    }
}
```

### Example 2: Vehicle Counting with GPIO

```python
# config/settings.py
TARGET_CLASSES = ["car", "truck", "bus"]
TRIGGERS = {
    "car": {
        "enabled": True,
        "action": "gpio",
        "min_confidence": 0.6,
        "gpio_pin": "relay_1"
    }
}
```

### Example 3: Multi-Action Trigger

Create custom multi-action handler in `src/event_handler.py`:

```python
def _action_multi(self, detection: Detection, config: dict) -> bool:
    """Execute multiple actions"""
    self._action_log(detection, config)
    self._action_save(detection, config)
    self._action_notify(detection, config)
    return True
```

## Troubleshooting

### Camera Not Initializing

**Issue**: `Camera initialization failed`

**Solution**:
- Check camera is properly connected
- Verify camera permissions
- Ensure no other process is using the camera

### Model Loading Error

**Issue**: `Failed to load model`

**Solution**:
- Verify model file exists at `MODEL_PATH`
- Check model format is `.mud`
- Ensure sufficient memory available

### Low Detection Accuracy

**Issue**: False positives or missed detections

**Solution**:
- Adjust `CONFIDENCE_THRESHOLD`
- Improve lighting conditions
- Use custom trained model for your specific use case
- Ensure target objects are within camera view and focus

### GPIO Not Responding

**Issue**: GPIO actions not triggering hardware

**Solution**:
- Verify GPIO pin numbers in `GPIO_PINS`
- Check hardware connections
- Ensure proper permissions for GPIO access

## Contributing

Contributions are welcome! Please feel free to submit a Pull Request.

1. Fork the repository
2. Create your feature branch (`git checkout -b feature/AmazingFeature`)
3. Commit your changes (`git commit -m 'Add some AmazingFeature'`)
4. Push to the branch (`git push origin feature/AmazingFeature`)
5. Open a Pull Request

## License

This project is licensed under the MIT License - see the LICENSE file for details.

---

**Made for MaixCAM Pro** | [Documentation](https://wiki.sipeed.com/) | [MaixHub](https://maixhub.com/)
