# Training Custom Models for MaixCAM Pro

This guide walks you through the process of training custom object detection models for the MaixCAM Pro using MaixHub.

## Table of Contents

- [Overview](#overview)
- [Prerequisites](#prerequisites)
- [Method 1: MaixHub Online Training](#method-1-maixhub-online-training)
- [Method 2: Local Training with YOLOv5](#method-2-local-training-with-yolov5)
- [Dataset Preparation](#dataset-preparation)
- [Model Optimization](#model-optimization)
- [Deployment to MaixCAM Pro](#deployment-to-maixcam-pro)
- [Testing and Validation](#testing-and-validation)
- [Best Practices](#best-practices)
- [Troubleshooting](#troubleshooting)

## Overview

MaixCAM Pro supports YOLOv5 models in the `.mud` format (MaixHub Universal Deep learning model). You can train custom models for specific detection tasks:

- Product quality inspection
- Custom object recognition
- Person/face detection
- Vehicle detection
- Industrial automation
- Agriculture monitoring

## Prerequisites

### Hardware Requirements

- Computer with internet connection
- (Optional) GPU for local training (NVIDIA with CUDA support)
- MaixCAM Pro device for testing

### Software Requirements

- MaixHub account (free): https://maixhub.com/
- Web browser
- (For local training) Python 3.8+, PyTorch

### Dataset Requirements

- **Minimum**: 100 images per class
- **Recommended**: 500-1000 images per class
- **Image format**: JPG, PNG
- **Resolution**: 640x640 or similar
- **Annotations**: YOLO format or COCO format

## Method 1: MaixHub Online Training

MaixHub provides a cloud-based training platform optimized for MaixCAM devices. This is the recommended approach for beginners.

### Step 1: Create MaixHub Account

1. Visit https://maixhub.com/
2. Click "Sign Up" and create an account
3. Verify your email address
4. Log in to your account

### Step 2: Create a New Project

1. Navigate to "Projects" → "New Project"
2. Select project type:
   - **Object Detection** (YOLOv5)
   - Classification
   - Segmentation
3. Name your project (e.g., "Custom Product Detector")
4. Choose device target: **MaixCAM Pro**
5. Click "Create Project"

### Step 3: Upload Dataset

#### Option A: Upload Images Directly

1. Click "Dataset" → "Upload Images"
2. Select and upload your images (supports batch upload)
3. Wait for upload to complete

#### Option B: Use Pre-labeled Dataset

1. Prepare dataset in YOLO format:
   ```
   dataset/
   ├── images/
   │   ├── train/
   │   │   ├── img001.jpg
   │   │   ├── img002.jpg
   │   │   └── ...
   │   └── val/
   │       ├── img101.jpg
   │       └── ...
   └── labels/
       ├── train/
       │   ├── img001.txt
       │   ├── img002.txt
       │   └── ...
       └── val/
           ├── img101.txt
           └── ...
   ```

2. Create ZIP archive of dataset
3. Upload via "Import Dataset" → "YOLO Format"

#### Label Format (YOLO)

Each `.txt` file contains one line per object:
```
<class_id> <x_center> <y_center> <width> <height>
```

Values are normalized (0.0 to 1.0):
```
0 0.5 0.5 0.3 0.4
1 0.2 0.3 0.15 0.2
```

### Step 4: Label Your Data (if not pre-labeled)

1. Click "Dataset" → "Label"
2. For each image:
   - Click and drag to draw bounding box
   - Select class from dropdown
   - Press "Next" to move to next image
3. Use keyboard shortcuts:
   - `Space`: Next image
   - `Backspace`: Previous image
   - `Delete`: Remove selected box
   - `1-9`: Quick class selection

**Labeling Tips:**
- Draw tight bounding boxes around objects
- Include object variations (angles, lighting, occlusion)
- Be consistent with box boundaries
- Label all instances of target objects

### Step 5: Configure Training Parameters

1. Navigate to "Training" → "Configuration"
2. Set parameters:

   **Model Architecture:**
   - YOLOv5n (nano): Fastest, lowest accuracy
   - YOLOv5s (small): Balanced (recommended)
   - YOLOv5m (medium): Higher accuracy, slower
   - YOLOv5l (large): Best accuracy, slowest

   **Training Parameters:**
   ```
   Input Size: 640x640 (recommended)
   Batch Size: 16 (adjust based on dataset size)
   Epochs: 100-300 (more for complex tasks)
   Learning Rate: 0.01 (auto is fine)
   Augmentation: Enable (recommended)
   ```

   **Advanced Options:**
   - Enable data augmentation
   - Set class weights (for imbalanced datasets)
   - Configure IoU threshold: 0.45 (default)
   - Confidence threshold: 0.25 (default)

### Step 6: Start Training

1. Review configuration
2. Click "Start Training"
3. Monitor training progress:
   - Loss curves (should decrease over time)
   - mAP (mean Average Precision) - should increase
   - Precision and Recall metrics
   - Sample predictions

**Training Time Estimates:**
- Small dataset (100-500 images): 10-30 minutes
- Medium dataset (500-2000 images): 30-90 minutes
- Large dataset (2000+ images): 1-3 hours

### Step 7: Evaluate Model Performance

1. Wait for training to complete
2. Review metrics:
   - **mAP@0.5**: Overall detection accuracy
   - **Precision**: Ratio of correct predictions
   - **Recall**: Ratio of detected objects
   - **F1 Score**: Harmonic mean of precision/recall

3. Examine confusion matrix:
   - Diagonal values = correct predictions
   - Off-diagonal = misclassifications

4. View prediction samples:
   - Check for false positives
   - Identify missed detections
   - Verify bounding box accuracy

**Good Performance Indicators:**
- mAP@0.5 > 0.7 (70%)
- Precision > 0.8
- Recall > 0.7
- Consistent predictions across test images

### Step 8: Export Model

1. Navigate to "Export" → "Download Model"
2. Select format: **MUD (MaixHub Universal)**
3. Choose quantization:
   - **None**: Full precision (larger, slower)
   - **INT8**: Quantized (recommended for MaixCAM)
4. Click "Export"
5. Download `.mud` file

The exported model is optimized for MaixCAM Pro hardware.

## Method 2: Local Training with YOLOv5

For advanced users who want more control over the training process.

### Step 1: Set Up Environment

```bash
# Clone YOLOv5 repository
git clone https://github.com/ultralytics/yolov5
cd yolov5

# Create virtual environment
python3 -m venv venv
source venv/bin/activate  # On Windows: venv\Scripts\activate

# Install dependencies
pip install -r requirements.txt
pip install onnx onnx-simplifier
```

### Step 2: Prepare Dataset

Create dataset structure:
```
custom_dataset/
├── images/
│   ├── train/
│   └── val/
├── labels/
│   ├── train/
│   └── val/
└── data.yaml
```

Create `data.yaml`:
```yaml
# Dataset configuration
path: /path/to/custom_dataset
train: images/train
val: images/val

# Classes
nc: 3  # number of classes
names: ['class1', 'class2', 'class3']
```

### Step 3: Train Model Locally

```bash
# Train YOLOv5s model
python train.py \
  --img 640 \
  --batch 16 \
  --epochs 100 \
  --data custom_dataset/data.yaml \
  --weights yolov5s.pt \
  --cache \
  --device 0  # Use GPU 0 (or 'cpu' for CPU training)
```

**Training Parameters:**
- `--img`: Input image size
- `--batch`: Batch size (reduce if out of memory)
- `--epochs`: Number of training epochs
- `--data`: Path to dataset config
- `--weights`: Pre-trained weights to start from
- `--cache`: Cache images for faster training
- `--device`: GPU device ID or 'cpu'

**Monitor Training:**
```bash
# View TensorBoard logs
tensorboard --logdir runs/train
```

### Step 4: Convert to ONNX

After training, convert to ONNX format:

```bash
# Export trained model to ONNX
python export.py \
  --weights runs/train/exp/weights/best.pt \
  --include onnx \
  --img 640 \
  --simplify
```

This creates `best.onnx` file.

### Step 5: Convert ONNX to MUD

Use MaixHub conversion tool:

1. Go to https://maixhub.com/model/convert
2. Upload your ONNX model
3. Select target: **MaixCAM Pro**
4. Configure quantization: **INT8** (recommended)
5. Click "Convert"
6. Download `.mud` file

Alternatively, use MaixPy tools locally:
```bash
# Install MaixPy conversion tools
pip install maixpy-tools

# Convert ONNX to MUD
maixpy_tools convert \
  --input best.onnx \
  --output model.mud \
  --target maixcam \
  --quantize int8
```

## Dataset Preparation

### Data Collection Best Practices

1. **Variety**: Capture objects in different:
   - Lighting conditions (bright, dim, shadows)
   - Angles (front, side, top, rotated)
   - Distances (close-up, far away)
   - Backgrounds (simple, cluttered)
   - Occlusions (partially hidden)

2. **Quality**:
   - Use good resolution images (minimum 640x640)
   - Avoid blurry or out-of-focus images
   - Ensure consistent image quality
   - Remove corrupted images

3. **Balance**:
   - Similar number of samples per class
   - If imbalanced, use class weights during training

4. **Split**:
   - Training: 70-80%
   - Validation: 10-15%
   - Test: 10-15%

### Data Augmentation

Enable these augmentations on MaixHub:

- **Horizontal flip**: Mirror images
- **Rotation**: ±15 degrees
- **Scale**: 0.8x to 1.2x
- **Translation**: ±10%
- **Brightness/Contrast**: ±20%
- **Mosaic**: Combine multiple images

### Annotation Tools

**Recommended Tools:**

1. **LabelImg** (Desktop):
   ```bash
   pip install labelImg
   labelImg
   ```
   - Simple, fast for small datasets
   - Direct YOLO format export

2. **Roboflow** (Web):
   - https://roboflow.com/
   - Auto-annotation features
   - Built-in augmentation
   - Easy dataset export

3. **CVAT** (Web/Self-hosted):
   - https://cvat.ai/
   - Professional-grade annotation
   - Team collaboration
   - Multiple format support

4. **Labelbox** (Web):
   - https://labelbox.com/
   - Advanced features
   - API integration
   - Quality assurance tools

## Model Optimization

### Improving Model Accuracy

If your model accuracy is low (mAP < 60%):

1. **Increase Dataset Size**:
   - Add more training images (aim for 500+ per class)
   - Ensure variety in examples

2. **Better Labeling**:
   - Review and correct annotation errors
   - Ensure tight, consistent bounding boxes
   - Label all object instances

3. **Adjust Training Parameters**:
   - Increase epochs (200-300)
   - Try different model sizes (YOLOv5m or YOLOv5l)
   - Enable more augmentation

4. **Balance Dataset**:
   - Ensure similar samples per class
   - Use class weights if imbalanced

5. **Clean Data**:
   - Remove low-quality images
   - Remove outliers and edge cases
   - Ensure consistent image quality

### Reducing Model Size

If model is too large or slow:

1. **Use Smaller Architecture**:
   - YOLOv5n (fastest, smallest)
   - YOLOv5s (balanced)

2. **Quantization**:
   - INT8 quantization (4x smaller, faster)
   - Minimal accuracy loss (1-2%)

3. **Reduce Input Size**:
   - Try 416x416 instead of 640x640
   - Faster inference, slightly lower accuracy

4. **Prune Unnecessary Classes**:
   - Only include classes you need
   - Remove redundant categories

### Transfer Learning Tips

Start from pre-trained weights for better results:

- **COCO pre-trained**: Good for general objects
- **Domain-specific**: Use similar task weights if available
- **Fine-tuning**: Train with lower learning rate (0.001)

## Deployment to MaixCAM Pro

### Step 1: Upload Model to Device

```bash
# Upload via SCP
scp your_model.mud root@<maixcam-ip>:/root/models/

# Or use MaixPy IDE file manager
# Navigate to /root/models/ and upload
```

### Step 2: Update Configuration

Edit `config/settings.py`:

```python
# Update model path
MODEL_PATH = "/root/models/your_model.mud"

# Update target classes (must match training classes)
TARGET_CLASSES = ["class1", "class2", "class3"]

# Adjust confidence threshold
CONFIDENCE_THRESHOLD = 0.5  # Increase if too many false positives

# Configure triggers for your classes
TRIGGERS = {
    "class1": {
        "enabled": True,
        "action": "notify",
        "min_confidence": 0.6
    },
    "class2": {
        "enabled": True,
        "action": "log",
        "min_confidence": 0.7
    }
}
```

### Step 3: Test on Device

```bash
# SSH into device
ssh root@<maixcam-ip>

# Navigate to project
cd /root/maixcam-automation

# Run application
python main.py
```

Monitor output for:
- Model loading success
- Detection confidence scores
- Frame rate (FPS)
- Memory usage

## Testing and Validation

### Performance Metrics

Test your deployed model:

1. **Accuracy**:
   - Test on new, unseen images
   - Verify detection accuracy matches training metrics
   - Check for false positives/negatives

2. **Speed**:
   - Measure FPS (frames per second)
   - Should achieve 10-30 FPS depending on model
   - YOLOv5n: 20-30 FPS
   - YOLOv5s: 15-25 FPS
   - YOLOv5m: 10-15 FPS

3. **Reliability**:
   - Test in various lighting conditions
   - Test with different camera angles
   - Test with moving objects
   - Test edge cases

### Benchmark Testing

Create a test script:

```python
import time
from src.camera_manager import CameraManager
from src.detector import ObjectDetector
from config.settings import Settings

settings = Settings()
camera = CameraManager(settings)
detector = ObjectDetector(settings)

# Run benchmark
frame_times = []
for i in range(100):
    start = time.time()

    frame = camera.read()
    detections = detector.detect(frame)

    elapsed = time.time() - start
    frame_times.append(elapsed)

    print(f"Frame {i}: {len(detections)} objects, {elapsed*1000:.1f}ms")

avg_time = sum(frame_times) / len(frame_times)
fps = 1.0 / avg_time

print(f"\nAverage FPS: {fps:.1f}")
print(f"Average latency: {avg_time*1000:.1f}ms")
```

### Validation Checklist

- [ ] Model loads without errors
- [ ] Detections appear accurate
- [ ] Confidence scores are reasonable (>0.5 for true positives)
- [ ] FPS meets requirements (>10 FPS)
- [ ] No excessive false positives
- [ ] Handles edge cases gracefully
- [ ] Works in target lighting conditions
- [ ] Memory usage is stable

## Best Practices

### Dataset Collection

1. **Capture Real-World Scenarios**:
   - Use actual deployment environment
   - Include typical variations
   - Account for seasonal changes

2. **Avoid Bias**:
   - Don't collect all images at once
   - Vary lighting throughout day
   - Include different operators/users

3. **Negative Examples**:
   - Include backgrounds without objects
   - Include similar but different objects
   - Include partial views and occlusions

### Training Strategy

1. **Start Small**:
   - Begin with 100-200 images
   - Train quick model (YOLOv5n, 50 epochs)
   - Identify problems early

2. **Iterate**:
   - Review mistakes
   - Add challenging examples
   - Retrain with improvements

3. **Progressive Refinement**:
   - Start with coarse labels
   - Refine bounding boxes
   - Add difficult cases

### Model Selection

| Use Case | Model | Expected FPS | Accuracy |
|----------|-------|--------------|----------|
| Fast detection | YOLOv5n | 25-30 | Good |
| Balanced | YOLOv5s | 15-25 | Better |
| High accuracy | YOLOv5m | 10-15 | Best |
| Real-time critical | YOLOv5n + Low res | 30+ | Good |

### Optimization Tips

1. **Resolution vs Speed**:
   - Higher resolution = better accuracy, slower
   - Lower resolution = faster, may miss small objects
   - Sweet spot: 640x640 for YOLOv5s

2. **Confidence Threshold**:
   - Higher threshold = fewer false positives
   - Lower threshold = catch more objects, more noise
   - Tune based on application requirements

3. **NMS Threshold**:
   - Controls duplicate detection suppression
   - Default 0.45 works well
   - Increase (0.6) for overlapping objects
   - Decrease (0.3) for separate detections

## Troubleshooting

### Common Training Issues

**Problem**: Training loss not decreasing

**Solutions**:
- Reduce learning rate (0.001)
- Check dataset labels for errors
- Ensure sufficient data variety
- Try different model architecture
- Increase batch size if possible

---

**Problem**: Low mAP (<50%)

**Solutions**:
- Add more training data
- Improve label quality
- Enable more augmentation
- Train for more epochs
- Use larger model (YOLOv5m)
- Check for class imbalance

---

**Problem**: Overfitting (high train accuracy, low validation)

**Solutions**:
- Add more training data
- Enable stronger augmentation
- Reduce model complexity
- Use early stopping
- Add regularization

---

**Problem**: Model not learning (loss stays constant)

**Solutions**:
- Check dataset labels are correct
- Verify data format is correct
- Ensure sufficient variety in dataset
- Try higher learning rate (0.01)
- Check for corrupted images

### Common Deployment Issues

**Problem**: Model file not found

**Solutions**:
```bash
# Verify model exists
ssh root@<maixcam-ip>
ls -la /root/models/

# Check permissions
chmod 644 /root/models/your_model.mud

# Verify path in settings.py
cat /root/maixcam-automation/config/settings.py | grep MODEL_PATH
```

---

**Problem**: Low FPS on device

**Solutions**:
- Use smaller model (YOLOv5n)
- Reduce input resolution (416x416)
- Enable INT8 quantization
- Reduce MAX_DETECTIONS in settings
- Disable debug display features

---

**Problem**: Poor detection accuracy on device

**Solutions**:
- Verify model matches training performance
- Check CONFIDENCE_THRESHOLD setting
- Ensure proper lighting conditions
- Verify camera focus and exposure
- Test with training-like conditions first

---

**Problem**: Out of memory errors

**Solutions**:
- Use smaller model
- Reduce input resolution
- Reduce batch size (if applicable)
- Close other applications on device
- Restart device

---

**Problem**: Incorrect class predictions

**Solutions**:
- Verify class names match training
- Check TARGET_CLASSES in settings.py
- Review model labels: `detector.class_names`
- Ensure model file is correct version
- Re-export model from MaixHub

## Additional Resources

### Documentation

- **MaixHub Documentation**: https://wiki.sipeed.com/maixhub
- **YOLOv5 Documentation**: https://docs.ultralytics.com/
- **MaixPy Documentation**: https://wiki.sipeed.com/maixpy/

### Communities

- **MaixHub Forum**: https://maixhub.com/discussion
- **Sipeed Forum**: https://bbs.sipeed.com/
- **GitHub Issues**: https://github.com/bemindlab/Maixcam-Camera-Automation/issues

### Example Datasets

- **Roboflow Universe**: https://universe.roboflow.com/
- **Open Images**: https://storage.googleapis.com/openimages/web/index.html
- **COCO Dataset**: https://cocodataset.org/

### Training Services

- **MaixHub Cloud**: Included with free account
- **Google Colab**: Free GPU for training
- **AWS SageMaker**: Professional training platform
- **Paperspace**: GPU rental for training

---

**Need Help?** Open an issue on our GitHub repository with:
- Training configuration
- Dataset statistics
- Error messages
- Performance metrics
