# Environment Configuration Guide

This guide explains how to configure the MaixCAM Automation application using environment variables.

## Table of Contents

- [Overview](#overview)
- [Quick Start](#quick-start)
- [Configuration Methods](#configuration-methods)
- [Environment Variables Reference](#environment-variables-reference)
- [Examples](#examples)
- [Best Practices](#best-practices)
- [Troubleshooting](#troubleshooting)

## Overview

The application supports three configuration methods, loaded in this priority order:

1. **Environment variables** (highest priority)
2. **`.env` file** (local development)
3. **JSON config file** (optional)
4. **Default values** (fallback)

This allows you to:
- Configure different settings for development and production
- Override settings without modifying code
- Keep sensitive data out of version control
- Manage configurations across multiple devices

## Quick Start

### Method 1: Using .env File (Recommended for Development)

1. Copy the example file:
   ```bash
   cp .env.example .env
   ```

2. Edit `.env` with your settings:
   ```bash
   nano .env
   ```

3. Run the application:
   ```bash
   python main.py
   ```

### Method 2: Using System Environment Variables

```bash
# Set environment variables
export MODEL_PATH="/root/models/custom_model.mud"
export CONFIDENCE_THRESHOLD=0.7
export TARGET_CLASSES="person,car"

# Run application
python main.py
```

### Method 3: Using JSON Config File

```bash
# Create config file
cat > config.json <<EOF
{
  "model_path": "/root/models/custom_model.mud",
  "confidence_threshold": 0.7,
  "target_classes": ["person", "car"]
}
EOF

# Run with config file
python main.py --config config.json
```

## Configuration Methods

### Priority Order

Settings are loaded in this order (later overrides earlier):

```
Default Values → .env File → Environment Variables → JSON Config File
```

**Example:**
- Default `CONFIDENCE_THRESHOLD`: `0.5`
- `.env` file sets: `0.6`
- Environment variable: `0.7`
- Final value used: `0.7`

### .env File

The `.env` file is automatically loaded from the project root directory. It's perfect for local development.

**Advantages:**
- Easy to edit
- Not committed to git (kept in `.gitignore`)
- Project-specific settings
- Good for local testing

**Location:** `/path/to/project/.env`

### Environment Variables

System environment variables are loaded from the shell environment.

**Advantages:**
- No files to manage
- Perfect for production/deployment
- Can be set by Docker, systemd, etc.
- Portable across systems

**Setting environment variables:**

```bash
# Temporary (current session)
export CAMERA_WIDTH=800

# Permanent (add to ~/.bashrc or ~/.profile)
echo 'export CAMERA_WIDTH=800' >> ~/.bashrc
source ~/.bashrc

# For systemd service
# Edit /etc/systemd/system/maixcam.service
[Service]
Environment="CAMERA_WIDTH=800"
Environment="MODEL_PATH=/root/models/custom.mud"
```

### JSON Config File

Optional JSON configuration file for structured settings.

**Advantages:**
- Human-readable
- Version controllable (if not sensitive)
- Easy to share
- Good for complex configurations

**Usage:**
```python
from config.settings import Settings

settings = Settings(config_path="/path/to/config.json")
```

## Environment Variables Reference

### Camera Settings

| Variable | Type | Default | Description |
|----------|------|---------|-------------|
| `CAMERA_WIDTH` | int | `640` | Camera frame width in pixels |
| `CAMERA_HEIGHT` | int | `480` | Camera frame height in pixels |
| `CAMERA_FPS` | int | `30` | Camera frames per second |

**Example:**
```bash
CAMERA_WIDTH=800
CAMERA_HEIGHT=600
CAMERA_FPS=25
```

### Display Settings

| Variable | Type | Default | Description |
|----------|------|---------|-------------|
| `DISPLAY_ENABLED` | bool | `true` | Enable display output |
| `SHOW_FPS` | bool | `true` | Show FPS counter on display |
| `SHOW_DEBUG_INFO` | bool | `true` | Show debug information |

**Boolean values:** `true`, `1`, `yes`, `on` = True; anything else = False

**Example:**
```bash
DISPLAY_ENABLED=true
SHOW_FPS=false
SHOW_DEBUG_INFO=true
```

### Detection Settings

| Variable | Type | Default | Description |
|----------|------|---------|-------------|
| `MODEL_PATH` | string | `/root/models/yolov5s.mud` | Path to model file |
| `CONFIDENCE_THRESHOLD` | float | `0.5` | Minimum detection confidence (0.0-1.0) |
| `NMS_THRESHOLD` | float | `0.45` | Non-maximum suppression threshold |
| `MAX_DETECTIONS` | int | `20` | Maximum detections per frame |
| `TARGET_CLASSES` | list | `[]` | Classes to detect (comma-separated) |

**Example:**
```bash
MODEL_PATH=/root/models/custom_person.mud
CONFIDENCE_THRESHOLD=0.65
NMS_THRESHOLD=0.4
MAX_DETECTIONS=10
TARGET_CLASSES=person,car,dog
```

### Automation Settings

| Variable | Type | Default | Description |
|----------|------|---------|-------------|
| `TRIGGER_COOLDOWN_MS` | int | `1000` | Minimum time between triggers (ms) |
| `SAVE_DETECTIONS` | bool | `false` | Save detection images |
| `SAVE_PATH` | string | `/root/captures` | Path for saved images/logs |

**Example:**
```bash
TRIGGER_COOLDOWN_MS=2000
SAVE_DETECTIONS=true
SAVE_PATH=/mnt/storage/detections
```

### Event Triggers

| Variable | Type | Default | Description |
|----------|------|---------|-------------|
| `TRIGGERS` | JSON | See below | Trigger configuration |

**Format:** JSON object with class names as keys

**Default:**
```json
{
  "person": {
    "enabled": true,
    "action": "notify",
    "min_confidence": 0.6
  },
  "car": {
    "enabled": true,
    "action": "log",
    "min_confidence": 0.5
  }
}
```

**Example:**
```bash
TRIGGERS='{"person":{"enabled":true,"action":"gpio","min_confidence":0.7,"gpio_pin":"relay_1"}}'
```

### GPIO Settings

| Variable | Type | Default | Description |
|----------|------|---------|-------------|
| `GPIO_PINS` | JSON | See below | GPIO pin mapping |

**Default:**
```json
{
  "led_status": 14,
  "relay_1": 15,
  "buzzer": 16
}
```

**Example:**
```bash
GPIO_PINS='{"led_status":14,"relay_1":15,"buzzer":16,"relay_2":17}'
```

### Optional Settings

| Variable | Type | Default | Description |
|----------|------|---------|-------------|
| `LOG_LEVEL` | string | `INFO` | Logging level (DEBUG/INFO/WARNING/ERROR) |
| `LOG_FILE` | string | `/root/maixcam-automation/app.log` | Log file path |
| `VERBOSE` | bool | `false` | Enable verbose output |
| `ENABLE_PROFILING` | bool | `false` | Enable performance profiling |

**Example:**
```bash
LOG_LEVEL=DEBUG
LOG_FILE=/var/log/maixcam/app.log
VERBOSE=true
ENABLE_PROFILING=false
```

## Examples

### Example 1: High-Performance Person Detection

```bash
# .env file
CAMERA_WIDTH=416
CAMERA_HEIGHT=416
CAMERA_FPS=30

MODEL_PATH=/root/models/yolov5n_coco.mud
CONFIDENCE_THRESHOLD=0.7
TARGET_CLASSES=person

TRIGGERS={"person":{"enabled":true,"action":"notify","min_confidence":0.75}}

SHOW_DEBUG_INFO=false
```

### Example 2: Security Monitoring

```bash
# .env file
CAMERA_WIDTH=640
CAMERA_HEIGHT=480

MODEL_PATH=/root/models/person_detector.mud
CONFIDENCE_THRESHOLD=0.6

SAVE_DETECTIONS=true
SAVE_PATH=/mnt/usb/security/captures

TRIGGERS={"person":{"enabled":true,"action":"gpio","min_confidence":0.65,"gpio_pin":"buzzer"}}

GPIO_PINS={"buzzer":16,"led_status":14,"siren":15}
```

### Example 3: Traffic Monitoring

```bash
# .env file
CAMERA_WIDTH=800
CAMERA_HEIGHT=600

MODEL_PATH=/root/models/vehicle_detector.mud
CONFIDENCE_THRESHOLD=0.5
TARGET_CLASSES=car,truck,bus,motorcycle

TRIGGERS={"car":{"enabled":true,"action":"log","min_confidence":0.6},"truck":{"enabled":true,"action":"log","min_confidence":0.6}}

SAVE_DETECTIONS=true
TRIGGER_COOLDOWN_MS=500
```

### Example 4: Development Mode

```bash
# .env file
CAMERA_WIDTH=640
CAMERA_HEIGHT=480
CAMERA_FPS=15

MODEL_PATH=/root/models/yolov5s_coco.mud
CONFIDENCE_THRESHOLD=0.3

DISPLAY_ENABLED=true
SHOW_FPS=true
SHOW_DEBUG_INFO=true

LOG_LEVEL=DEBUG
VERBOSE=true
```

## Best Practices

### Security

1. **Never commit `.env` files to git**
   - Already in `.gitignore`
   - Contains sensitive configuration

2. **Use `.env.example` as template**
   - Commit this to git
   - Contains no sensitive data
   - Documents available options

3. **Restrict file permissions**
   ```bash
   chmod 600 .env
   ```

### Organization

1. **Use descriptive comments in .env**
   ```bash
   # Camera Configuration
   CAMERA_WIDTH=640
   CAMERA_HEIGHT=480

   # Detection Model
   MODEL_PATH=/root/models/custom.mud
   ```

2. **Group related settings**
   ```bash
   # === CAMERA SETTINGS ===
   CAMERA_WIDTH=640
   CAMERA_HEIGHT=480

   # === DETECTION SETTINGS ===
   MODEL_PATH=/root/models/yolov5s.mud
   CONFIDENCE_THRESHOLD=0.5
   ```

3. **Document custom values**
   ```bash
   # Higher confidence for fewer false positives
   CONFIDENCE_THRESHOLD=0.75
   ```

### Deployment

1. **Use environment-specific .env files**
   ```bash
   # Development
   .env.development

   # Production
   .env.production

   # Testing
   .env.test
   ```

2. **Load correct environment**
   ```bash
   # Copy appropriate env file
   cp .env.production .env
   python main.py
   ```

3. **Use systemd environment files**
   ```ini
   # /etc/systemd/system/maixcam.service
   [Service]
   EnvironmentFile=/root/maixcam-automation/.env
   ExecStart=/usr/bin/python /root/maixcam-automation/main.py
   ```

### Validation

1. **Check configuration on startup**
   ```python
   from config.settings import Settings

   settings = Settings()
   info = settings.get_env_info()
   print(f"Configuration: {info['config_summary']}")
   ```

2. **Validate critical settings**
   ```python
   settings = Settings()

   if not Path(settings.MODEL_PATH).exists():
       raise FileNotFoundError(f"Model not found: {settings.MODEL_PATH}")

   if settings.CONFIDENCE_THRESHOLD < 0 or settings.CONFIDENCE_THRESHOLD > 1:
       raise ValueError("CONFIDENCE_THRESHOLD must be between 0 and 1")
   ```

## Troubleshooting

### Settings Not Loading

**Problem:** Environment variables not being applied

**Solutions:**

1. Check .env file exists and has correct format:
   ```bash
   cat .env
   ```

2. Verify no syntax errors:
   ```bash
   # Each line should be KEY=VALUE
   # No spaces around =
   CAMERA_WIDTH=640  # Correct
   CAMERA_WIDTH = 640  # Incorrect
   ```

3. Check file permissions:
   ```bash
   ls -la .env
   chmod 600 .env
   ```

4. Verify environment variables are set:
   ```bash
   printenv | grep CAMERA_WIDTH
   ```

### Type Conversion Errors

**Problem:** Boolean or numeric values not parsed correctly

**Solutions:**

1. Use correct boolean values:
   ```bash
   # Correct
   DISPLAY_ENABLED=true
   SHOW_FPS=1

   # Incorrect
   DISPLAY_ENABLED=True  # Will be false
   SHOW_FPS=yes          # Works, but inconsistent
   ```

2. Check numeric formats:
   ```bash
   # Correct
   CONFIDENCE_THRESHOLD=0.5
   CAMERA_WIDTH=640

   # Incorrect
   CONFIDENCE_THRESHOLD=.5   # May fail
   CAMERA_WIDTH=640.0        # Will be converted to int
   ```

### JSON Parsing Errors

**Problem:** TRIGGERS or GPIO_PINS not loading

**Solutions:**

1. Use valid JSON format:
   ```bash
   # Correct (single quotes outside, double quotes inside)
   TRIGGERS='{"person":{"enabled":true,"action":"notify"}}'

   # Incorrect (single quotes inside JSON)
   TRIGGERS="{'person':{'enabled':True,'action':'notify'}}"
   ```

2. Validate JSON syntax:
   ```bash
   echo $TRIGGERS | python -m json.tool
   ```

3. Use compact format (no newlines):
   ```bash
   # Correct
   TRIGGERS='{"person":{"enabled":true}}'

   # Incorrect (multiline)
   TRIGGERS='{
     "person": {
       "enabled": true
     }
   }'
   ```

### Priority Confusion

**Problem:** Setting value different than expected

**Check priority order:**

```python
from config.settings import Settings

settings = Settings()
print(settings.get_env_info())

# Check each source:
# 1. Default value
# 2. .env file value
# 3. Environment variable
# 4. JSON config file value
```

### .env File Not Found

**Problem:** Application can't find .env file

**Solutions:**

1. Ensure .env is in project root:
   ```bash
   ls -la /root/maixcam-automation/.env
   ```

2. Check current working directory:
   ```bash
   pwd
   cd /root/maixcam-automation
   python main.py
   ```

3. Use absolute path:
   ```python
   settings = Settings(config_path="/absolute/path/to/.env")
   ```

## Testing Configuration

### View Current Configuration

```python
from config.settings import Settings

settings = Settings()

# Get configuration summary
info = settings.get_env_info()
print(f"ENV file exists: {info['env_file_exists']}")
print(f"Config: {info['config_summary']}")

# Check specific values
print(f"Model: {settings.MODEL_PATH}")
print(f"Confidence: {settings.CONFIDENCE_THRESHOLD}")
print(f"Target classes: {settings.TARGET_CLASSES}")
```

### Test Environment Loading

```bash
# Create test script
cat > test_env.py <<'EOF'
from config.settings import Settings

settings = Settings()
print(f"Camera: {settings.CAMERA_WIDTH}x{settings.CAMERA_HEIGHT}")
print(f"Model: {settings.MODEL_PATH}")
print(f"Confidence: {settings.CONFIDENCE_THRESHOLD}")
print(f"Triggers: {settings.TRIGGERS}")
EOF

# Run test
python test_env.py
```

## Additional Resources

- **Example file:** `.env.example`
- **Settings source:** `config/settings.py`
- **Main documentation:** `README.md`

---

**Questions?** Open an issue on GitHub or check the documentation.
