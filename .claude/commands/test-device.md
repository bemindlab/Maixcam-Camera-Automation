---
description: Test connection and functionality on MaixCAM Pro device
---

Test the MaixCAM Pro device connection and run diagnostics.

Steps:
1. Ask for device IP address if not provided

2. Test SSH connection:
   ```bash
   ssh root@<device-ip> "echo 'Connection successful'"
   ```

3. Check Python and MaixPy installation:
   ```bash
   ssh root@<device-ip> "python --version && python -c 'import maix; print(\"MaixPy available\")'"
   ```

4. Verify project files exist:
   ```bash
   ssh root@<device-ip> "ls -la /root/maixcam-automation/"
   ```

5. Check camera availability:
   ```bash
   ssh root@<device-ip> "python -c 'from maix import camera; cam = camera.Camera(); print(\"Camera initialized\"); del cam'"
   ```

6. Test model file:
   ```bash
   ssh root@<device-ip> "ls -lh /root/models/*.mud"
   ```

7. Run a quick detection test:
   ```bash
   ssh root@<device-ip> "cd /root/maixcam-automation && python -c '
   from config.settings import Settings
   from src.camera_manager import CameraManager
   from src.detector import ObjectDetector
   import time

   settings = Settings()
   camera = CameraManager(settings)
   detector = ObjectDetector(settings)

   print(\"Testing detection...\")
   start = time.time()
   frame = camera.read()
   detections = detector.detect(frame)
   elapsed = time.time() - start

   print(f\"Detection complete: {len(detections)} objects in {elapsed*1000:.1f}ms\")
   camera.release()
   '"
   ```

8. Provide a summary report with:
   - Connection status
   - Software versions
   - Camera status
   - Model status
   - Detection test results
   - Estimated FPS

9. If any tests fail, provide troubleshooting suggestions
