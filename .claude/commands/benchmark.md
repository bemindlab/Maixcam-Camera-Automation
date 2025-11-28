---
description: Run performance benchmark on the device
---

Run a comprehensive performance benchmark on the MaixCAM Pro device.

Create a benchmark script and execute it on the device to measure:
- Frame capture rate
- Detection inference time
- End-to-end pipeline latency
- Memory usage
- Model loading time

Steps:
1. Create benchmark script `scripts/benchmark.py`:

```python
"""Performance Benchmark Script"""

import time
import gc
from src.camera_manager import CameraManager
from src.detector import ObjectDetector
from src.display_manager import DisplayManager
from src.event_handler import EventHandler
from config.settings import Settings

def benchmark_camera(camera, iterations=100):
    """Benchmark camera capture"""
    times = []
    for _ in range(iterations):
        start = time.time()
        frame = camera.read()
        times.append(time.time() - start)

    avg = sum(times) / len(times)
    return {
        'avg_ms': avg * 1000,
        'fps': 1.0 / avg,
        'min_ms': min(times) * 1000,
        'max_ms': max(times) * 1000
    }

def benchmark_detection(detector, camera, iterations=100):
    """Benchmark object detection"""
    times = []
    detection_counts = []

    for _ in range(iterations):
        frame = camera.read()
        start = time.time()
        detections = detector.detect(frame)
        times.append(time.time() - start)
        detection_counts.append(len(detections))

    avg = sum(times) / len(times)
    return {
        'avg_ms': avg * 1000,
        'fps': 1.0 / avg,
        'min_ms': min(times) * 1000,
        'max_ms': max(times) * 1000,
        'avg_detections': sum(detection_counts) / len(detection_counts)
    }

def benchmark_pipeline(camera, detector, event_handler, display, iterations=100):
    """Benchmark full pipeline"""
    times = []

    for _ in range(iterations):
        start = time.time()

        frame = camera.read()
        detections = detector.detect(frame)
        actions = event_handler.process(detections)
        display.render(frame, detections, actions)

        times.append(time.time() - start)

    avg = sum(times) / len(times)
    return {
        'avg_ms': avg * 1000,
        'fps': 1.0 / avg,
        'min_ms': min(times) * 1000,
        'max_ms': max(times) * 1000
    }

def main():
    print("=" * 50)
    print("MaixCAM Automation Benchmark")
    print("=" * 50)

    settings = Settings()

    print(f"\nConfiguration:")
    print(f"  Model: {settings.MODEL_PATH}")
    print(f"  Resolution: {settings.CAMERA_WIDTH}x{settings.CAMERA_HEIGHT}")
    print(f"  Confidence: {settings.CONFIDENCE_THRESHOLD}")

    # Initialize components
    print("\nInitializing components...")
    camera = CameraManager(settings)
    detector = ObjectDetector(settings)
    display = DisplayManager(settings)
    event_handler = EventHandler(settings)

    # Warmup
    print("Warming up...")
    for _ in range(10):
        frame = camera.read()
        detector.detect(frame)

    gc.collect()

    # Benchmarks
    print("\n" + "-" * 50)
    print("Camera Capture Benchmark (100 iterations)")
    print("-" * 50)
    cam_results = benchmark_camera(camera)
    print(f"  Average: {cam_results['avg_ms']:.2f}ms ({cam_results['fps']:.1f} FPS)")
    print(f"  Min: {cam_results['min_ms']:.2f}ms")
    print(f"  Max: {cam_results['max_ms']:.2f}ms")

    print("\n" + "-" * 50)
    print("Detection Benchmark (100 iterations)")
    print("-" * 50)
    det_results = benchmark_detection(detector, camera)
    print(f"  Average: {det_results['avg_ms']:.2f}ms ({det_results['fps']:.1f} FPS)")
    print(f"  Min: {det_results['min_ms']:.2f}ms")
    print(f"  Max: {det_results['max_ms']:.2f}ms")
    print(f"  Avg Detections: {det_results['avg_detections']:.1f}")

    print("\n" + "-" * 50)
    print("Full Pipeline Benchmark (100 iterations)")
    print("-" * 50)
    pipe_results = benchmark_pipeline(camera, detector, event_handler, display)
    print(f"  Average: {pipe_results['avg_ms']:.2f}ms ({pipe_results['fps']:.1f} FPS)")
    print(f"  Min: {pipe_results['min_ms']:.2f}ms")
    print(f"  Max: {pipe_results['max_ms']:.2f}ms")

    # Cleanup
    camera.release()

    print("\n" + "=" * 50)
    print("Benchmark Complete")
    print("=" * 50)

if __name__ == "__main__":
    main()
```

2. Upload script to device:
   ```bash
   mkdir -p scripts
   scp scripts/benchmark.py root@<device-ip>:/root/maixcam-automation/scripts/
   ```

3. Execute benchmark:
   ```bash
   ssh root@<device-ip> "cd /root/maixcam-automation && python scripts/benchmark.py"
   ```

4. Analyze results and provide recommendations:
   - If FPS < 10: Suggest using smaller model or lower resolution
   - If detection time > 100ms: Model may be too complex
   - Compare results against expected performance for the model size

5. Save results to file for future reference
