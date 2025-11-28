"""
Event Handler - Processes detections and triggers actions
"""

import time
from pathlib import Path
from dataclasses import dataclass, field
from config.settings import Settings
from src.detector import Detection


@dataclass
class TriggerState:
    """Tracks state for a trigger"""
    last_triggered: float = 0.0
    trigger_count: int = 0
    active: bool = False


class EventHandler:
    """Handles detection events and triggers automation actions"""
    
    def __init__(self, settings: Settings):
        self.settings = settings
        self._trigger_states: dict[str, TriggerState] = {}
        self._action_handlers: dict[str, callable] = {
            "notify": self._action_notify,
            "log": self._action_log,
            "save": self._action_save,
            "gpio": self._action_gpio,
        }
        self._gpio_initialized = False
        self._init_gpio()
    
    def _init_gpio(self) -> None:
        """Initialize GPIO pins"""
        try:
            from maix import gpio
            self._gpio = gpio
            for name, pin in self.settings.GPIO_PINS.items():
                gpio.gpio_init(pin, gpio.GPIO_OUT)
            self._gpio_initialized = True
        except Exception as e:
            print(f"GPIO init skipped: {e}")
            self._gpio = None
    
    def process(self, detections: list[Detection]) -> list[str]:
        """Process detections and return list of triggered actions"""
        triggered_actions = []
        current_time = time.time() * 1000  # milliseconds
        
        for detection in detections:
            class_name = detection.class_name
            trigger_config = self.settings.get_trigger(class_name)
            
            if not trigger_config or not trigger_config.get("enabled", False):
                continue
            
            # Check confidence threshold
            min_conf = trigger_config.get("min_confidence", self.settings.CONFIDENCE_THRESHOLD)
            if detection.confidence < min_conf:
                continue
            
            # Check cooldown
            state = self._get_state(class_name)
            if current_time - state.last_triggered < self.settings.TRIGGER_COOLDOWN_MS:
                continue
            
            # Execute action
            action_type = trigger_config.get("action", "log")
            action_result = self._execute_action(action_type, detection, trigger_config)
            
            if action_result:
                # Update state
                state.last_triggered = current_time
                state.trigger_count += 1
                state.active = True
                
                triggered_actions.append(f"{action_type}: {class_name}")
        
        return triggered_actions
    
    def _get_state(self, class_name: str) -> TriggerState:
        """Get or create trigger state for a class"""
        if class_name not in self._trigger_states:
            self._trigger_states[class_name] = TriggerState()
        return self._trigger_states[class_name]
    
    def _execute_action(
        self,
        action_type: str,
        detection: Detection,
        config: dict
    ) -> bool:
        """Execute an action and return success status"""
        handler = self._action_handlers.get(action_type)
        if handler:
            try:
                return handler(detection, config)
            except Exception as e:
                print(f"Action error ({action_type}): {e}")
                return False
        return False
    
    def _action_notify(self, detection: Detection, config: dict) -> bool:
        """Notify action - print to console and optionally beep"""
        print(f"[NOTIFY] {detection.class_name} detected at {detection.center} "
              f"(conf: {detection.confidence:.0%})")
        
        # Beep if GPIO available
        if self._gpio_initialized and "buzzer" in self.settings.GPIO_PINS:
            pin = self.settings.GPIO_PINS["buzzer"]
            self._gpio.gpio_set(pin, 1)
            time.sleep(0.1)
            self._gpio.gpio_set(pin, 0)
        
        return True
    
    def _action_log(self, detection: Detection, config: dict) -> bool:
        """Log action - write to log file"""
        log_path = Path(self.settings.SAVE_PATH) / "detections.log"
        log_path.parent.mkdir(parents=True, exist_ok=True)
        
        timestamp = time.strftime("%Y-%m-%d %H:%M:%S")
        log_entry = (
            f"{timestamp} | {detection.class_name} | "
            f"conf={detection.confidence:.2f} | "
            f"pos={detection.bbox}\n"
        )
        
        with open(log_path, "a") as f:
            f.write(log_entry)
        
        return True
    
    def _action_save(self, detection: Detection, config: dict) -> bool:
        """Save action - placeholder for saving frame"""
        # This would need access to current frame
        # Typically done by passing frame through or using callback
        print(f"[SAVE] Would save frame for {detection.class_name}")
        return True
    
    def _action_gpio(self, detection: Detection, config: dict) -> bool:
        """GPIO action - control GPIO pins"""
        if not self._gpio_initialized:
            return False
        
        pin_name = config.get("pin", "relay_1")
        pin = self.settings.GPIO_PINS.get(pin_name)
        
        if pin is not None:
            value = config.get("value", 1)
            duration = config.get("duration", 0.5)
            
            self._gpio.gpio_set(pin, value)
            if duration > 0:
                time.sleep(duration)
                self._gpio.gpio_set(pin, 0)
            
            return True
        
        return False
    
    def get_stats(self) -> dict:
        """Get trigger statistics"""
        return {
            name: {
                "count": state.trigger_count,
                "active": state.active,
                "last": state.last_triggered
            }
            for name, state in self._trigger_states.items()
        }
    
    def reset_stats(self) -> None:
        """Reset all trigger statistics"""
        self._trigger_states.clear()
