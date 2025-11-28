# Pre-trained Models for MaixCAM Pro

This directory contains or references pre-trained models compatible with MaixCAM Pro.

## Available Models

### YOLOv5 Models (MaixHub)

Download from [MaixHub Model Zoo](https://maixhub.com/model/zoo):

#### 1. YOLOv5n - COCO (Nano - Fastest)
- **File**: `yolov5n_coco.mud`
- **Size**: ~5 MB
- **Classes**: 80 COCO classes (person, car, dog, etc.)
- **Performance**: 25-30 FPS
- **Accuracy**: mAP@0.5 ~40%
- **Use Case**: Real-time detection, general purpose
- **Download**: https://maixhub.com/model/zoo/yolov5n

```bash
# Download command
wget https://maixhub.com/models/yolov5n_coco.mud -O /root/models/yolov5n_coco.mud
```

#### 2. YOLOv5s - COCO (Small - Balanced)
- **File**: `yolov5s_coco.mud`
- **Size**: ~15 MB
- **Classes**: 80 COCO classes
- **Performance**: 15-20 FPS
- **Accuracy**: mAP@0.5 ~55%
- **Use Case**: General object detection, balanced speed/accuracy
- **Download**: https://maixhub.com/model/zoo/yolov5s

```bash
# Download command
wget https://maixhub.com/models/yolov5s_coco.mud -O /root/models/yolov5s_coco.mud
```

#### 3. YOLOv5m - COCO (Medium - Higher Accuracy)
- **File**: `yolov5m_coco.mud`
- **Size**: ~40 MB
- **Classes**: 80 COCO classes
- **Performance**: 10-15 FPS
- **Accuracy**: mAP@0.5 ~65%
- **Use Case**: Applications requiring higher accuracy
- **Download**: https://maixhub.com/model/zoo/yolov5m

```bash
# Download command
wget https://maixhub.com/models/yolov5m_coco.mud -O /root/models/yolov5m_coco.mud
```

### Specialized Models

#### 4. Face Detection
- **File**: `face_detector.mud`
- **Size**: ~3 MB
- **Classes**: face
- **Performance**: 30+ FPS
- **Use Case**: Face detection, people counting
- **Download**: https://maixhub.com/model/zoo/face-detection

```bash
wget https://maixhub.com/models/face_detector.mud -O /root/models/face_detector.mud
```

#### 5. Person Detection (Optimized)
- **File**: `person_detector.mud`
- **Size**: ~8 MB
- **Classes**: person
- **Performance**: 20-25 FPS
- **Accuracy**: mAP@0.5 ~75% for person class
- **Use Case**: Security, people counting, occupancy detection
- **Download**: https://maixhub.com/model/zoo/person-detection

```bash
wget https://maixhub.com/models/person_detector.mud -O /root/models/person_detector.mud
```

#### 6. Vehicle Detection
- **File**: `vehicle_detector.mud`
- **Size**: ~12 MB
- **Classes**: car, truck, bus, motorcycle, bicycle
- **Performance**: 15-20 FPS
- **Use Case**: Traffic monitoring, parking management
- **Download**: https://maixhub.com/model/zoo/vehicle-detection

```bash
wget https://maixhub.com/models/vehicle_detector.mud -O /root/models/vehicle_detector.mud
```

#### 7. Hand Gesture Recognition
- **File**: `hand_gesture.mud`
- **Size**: ~5 MB
- **Classes**: Various hand gestures
- **Performance**: 25+ FPS
- **Use Case**: Gesture control, interactive applications
- **Download**: https://maixhub.com/model/zoo/hand-gesture

```bash
wget https://maixhub.com/models/hand_gesture.mud -O /root/models/hand_gesture.mud
```

## COCO Dataset Classes

The 80 COCO classes detected by YOLOv5 models:

```python
COCO_CLASSES = [
    'person', 'bicycle', 'car', 'motorcycle', 'airplane', 'bus', 'train', 'truck', 'boat',
    'traffic light', 'fire hydrant', 'stop sign', 'parking meter', 'bench', 'bird', 'cat',
    'dog', 'horse', 'sheep', 'cow', 'elephant', 'bear', 'zebra', 'giraffe', 'backpack',
    'umbrella', 'handbag', 'tie', 'suitcase', 'frisbee', 'skis', 'snowboard', 'sports ball',
    'kite', 'baseball bat', 'baseball glove', 'skateboard', 'surfboard', 'tennis racket',
    'bottle', 'wine glass', 'cup', 'fork', 'knife', 'spoon', 'bowl', 'banana', 'apple',
    'sandwich', 'orange', 'broccoli', 'carrot', 'hot dog', 'pizza', 'donut', 'cake',
    'chair', 'couch', 'potted plant', 'bed', 'dining table', 'toilet', 'tv', 'laptop',
    'mouse', 'remote', 'keyboard', 'cell phone', 'microwave', 'oven', 'toaster', 'sink',
    'refrigerator', 'book', 'clock', 'vase', 'scissors', 'teddy bear', 'hair drier',
    'toothbrush'
]
```

## Model Selection Guide

| Use Case | Recommended Model | Expected FPS | Memory |
|----------|------------------|--------------|---------|
| General detection | YOLOv5s COCO | 15-20 | 15 MB |
| Fast detection | YOLOv5n COCO | 25-30 | 5 MB |
| High accuracy | YOLOv5m COCO | 10-15 | 40 MB |
| Face detection | Face Detector | 30+ | 3 MB |
| People counting | Person Detector | 20-25 | 8 MB |
| Traffic monitoring | Vehicle Detector | 15-20 | 12 MB |
| Gesture control | Hand Gesture | 25+ | 5 MB |

## Installation

### Download All Common Models

```bash
# Create models directory on device
ssh root@<device-ip> "mkdir -p /root/models"

# Download YOLOv5 models
ssh root@<device-ip> "cd /root/models && \
  wget https://maixhub.com/models/yolov5n_coco.mud && \
  wget https://maixhub.com/models/yolov5s_coco.mud && \
  wget https://maixhub.com/models/face_detector.mud && \
  wget https://maixhub.com/models/person_detector.mud"
```

### Upload Custom Model

```bash
# Upload your trained model
scp your_model.mud root@<device-ip>:/root/models/
```

## Using Models

### Update Configuration

Edit `config/settings.py`:

```python
# For COCO detection
MODEL_PATH = "/root/models/yolov5s_coco.mud"
TARGET_CLASSES = ["person", "car", "dog"]  # Filter specific classes

# For face detection
MODEL_PATH = "/root/models/face_detector.mud"
TARGET_CLASSES = []  # Detect all (just faces)

# For person detection
MODEL_PATH = "/root/models/person_detector.mud"
CONFIDENCE_THRESHOLD = 0.6  # Higher threshold for fewer false positives
```

### Runtime Model Switching

```python
from src.detector import ObjectDetector
from config.settings import Settings

settings = Settings()
detector = ObjectDetector(settings)

# Switch to different model
detector.load_model("/root/models/face_detector.mud")
```

## Performance Tuning

### For Higher FPS

1. Use smaller model (YOLOv5n)
2. Reduce input resolution:
   ```python
   CAMERA_WIDTH = 416
   CAMERA_HEIGHT = 416
   ```
3. Increase confidence threshold:
   ```python
   CONFIDENCE_THRESHOLD = 0.6  # Filter weak detections
   ```
4. Limit max detections:
   ```python
   MAX_DETECTIONS = 10
   ```

### For Higher Accuracy

1. Use larger model (YOLOv5m)
2. Lower confidence threshold:
   ```python
   CONFIDENCE_THRESHOLD = 0.3  # Catch more objects
   ```
3. Adjust NMS threshold:
   ```python
   NMS_THRESHOLD = 0.45  # Default is usually optimal
   ```

## Creating Custom Models

See [Training Custom Models](../docs/TRAINING_CUSTOM_MODELS.md) for detailed instructions on:

- Dataset preparation
- Training on MaixHub
- Local training with YOLOv5
- Model conversion to .mud format
- Optimization techniques

## Model Compatibility

### Supported Formats

- ✅ `.mud` - MaixHub Universal format (required)
- ❌ `.pt` - PyTorch format (must convert)
- ❌ `.onnx` - ONNX format (must convert to .mud)
- ❌ `.tflite` - TensorFlow Lite (must convert to .mud)

### Supported Architectures

- ✅ YOLOv5 (all sizes: n, s, m, l, x)
- ⚠️ YOLOv8 (limited support, check MaixHub)
- ❌ YOLOv3 (not supported)
- ❌ Faster R-CNN (not supported)
- ❌ SSD (not supported)

## Troubleshooting

### Model Won't Load

**Error**: `Model load error: Invalid model file`

**Solutions**:
- Verify file is in .mud format
- Check file isn't corrupted: `ls -lh /root/models/*.mud`
- Re-download from MaixHub
- Ensure sufficient storage space

### Low Detection Accuracy

**Solutions**:
- Use larger model (YOLOv5m instead of YOLOv5n)
- Lower confidence threshold
- Improve lighting conditions
- Ensure camera is in focus
- Train custom model for your specific objects

### Slow Performance

**Solutions**:
- Use smaller model (YOLOv5n)
- Reduce camera resolution
- Increase confidence threshold
- Reduce MAX_DETECTIONS
- Disable display features

## License

Pre-trained models from MaixHub are provided under their respective licenses. Check individual model pages for details.

Custom trained models inherit the license of the training framework (typically Apache 2.0 for YOLOv5).

## Additional Resources

- **MaixHub Model Zoo**: https://maixhub.com/model/zoo
- **Model Training Guide**: See `docs/TRAINING_CUSTOM_MODELS.md`
- **YOLOv5 Documentation**: https://docs.ultralytics.com/
- **MaixPy Documentation**: https://wiki.sipeed.com/maixpy/

---

**Need a specific model?** Check MaixHub or train your own following the [training guide](../docs/TRAINING_CUSTOM_MODELS.md).
