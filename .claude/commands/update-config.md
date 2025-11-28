---
description: Update configuration settings interactively
---

Interactively update the application configuration settings.

Steps:
1. Read current settings from `config/settings.py`

2. Ask the user which category they want to update:
   - Camera settings (resolution, FPS)
   - Detection settings (model, confidence threshold)
   - Triggers (add/modify/remove)
   - GPIO pins
   - Display settings

3. Based on selection, present current values and ask for new values

4. Update `config/settings.py` with the new values

5. Validate the changes:
   - Ensure numeric values are in valid ranges
   - Verify file paths exist (for models)
   - Check trigger action types are valid

6. Optionally create a backup config JSON:
   ```python
   settings.save_to_file("/root/config_backup.json")
   ```

7. Display a summary of changes made

Example interaction:
```
What would you like to configure?
1. Camera settings
2. Detection settings
3. Triggers
4. GPIO pins

User selects: 2

Current detection settings:
- MODEL_PATH: /root/models/yolov5s.mud
- CONFIDENCE_THRESHOLD: 0.5
- TARGET_CLASSES: []

What would you like to change?
- Model path: [keep current]
- Confidence threshold: 0.65
- Target classes: person,car

Updated settings saved!
```
