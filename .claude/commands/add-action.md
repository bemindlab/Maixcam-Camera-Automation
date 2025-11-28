---
description: Add a new custom action handler to the event system
---

Create a new custom action handler for the event handler system.

Steps:
1. Ask the user for:
   - Action name (e.g., "email", "webhook", "telegram")
   - Description of what the action should do
   - Required configuration parameters

2. Add the action handler method to `src/event_handler.py`:
   - Follow the naming convention: `_action_{name}`
   - Method signature: `def _action_{name}(self, detection: Detection, config: dict) -> bool`
   - Return True on success, False on failure
   - Add proper error handling

3. Register the handler in `EventHandler.__init__`:
   ```python
   self._action_handlers["{name}"] = self._action_{name}
   ```

4. Update `config/settings.py` with example trigger configuration in TRIGGERS dict

5. Add documentation comment explaining the action parameters

Example action handler:
```python
def _action_webhook(self, detection: Detection, config: dict) -> bool:
    """
    Webhook action - send HTTP POST request with detection data

    Config parameters:
        url (str): Webhook URL
        headers (dict): Optional HTTP headers
        timeout (int): Request timeout in seconds (default: 5)
    """
    import requests

    url = config.get("url")
    if not url:
        print("Webhook action: URL not configured")
        return False

    try:
        payload = {
            "class": detection.class_name,
            "confidence": detection.confidence,
            "bbox": detection.bbox,
            "timestamp": time.time()
        }

        headers = config.get("headers", {})
        timeout = config.get("timeout", 5)

        response = requests.post(url, json=payload, headers=headers, timeout=timeout)
        return response.status_code == 200

    except Exception as e:
        print(f"Webhook action error: {e}")
        return False
```
