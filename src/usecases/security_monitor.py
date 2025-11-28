"""
Security Monitor Use Case
Detect unauthorized persons and trigger alarms
"""

import time
from pathlib import Path
from dataclasses import dataclass, field
from src.detector import Detection
from config.settings import Settings


@dataclass
class SecurityEvent:
    """Security event record"""
    timestamp: float
    class_name: str
    confidence: float
    location: tuple[int, int]
    image_path: str = ""


class SecurityMonitor:
    """
    Security monitoring system that:
    - Detects persons in restricted areas
    - Triggers GPIO alarm
    - Saves images of security events
    - Logs all detections
    """

    def __init__(self, settings: Settings):
        self.settings = settings
        self._events: list[SecurityEvent] = []
        self._armed = False
        self._last_alert_time = 0.0
        self._alert_cooldown = 5000  # 5 seconds between alerts
        self._setup_directories()

    def _setup_directories(self) -> None:
        """Create necessary directories"""
        Path(self.settings.SAVE_PATH).mkdir(parents=True, exist_ok=True)
        Path(self.settings.SAVE_PATH, "security").mkdir(exist_ok=True)

    def arm(self) -> None:
        """Arm the security system"""
        self._armed = True
        print("[SECURITY] System ARMED")

    def disarm(self) -> None:
        """Disarm the security system"""
        self._armed = False
        print("[SECURITY] System DISARMED")

    def is_armed(self) -> bool:
        """Check if system is armed"""
        return self._armed

    def process_detections(
        self,
        detections: list[Detection],
        frame=None
    ) -> list[SecurityEvent]:
        """
        Process detections for security threats

        Args:
            detections: List of detected objects
            frame: Current camera frame (for saving)

        Returns:
            List of security events triggered
        """
        if not self._armed:
            return []

        events = []
        current_time = time.time() * 1000

        for detection in detections:
            # Only monitor persons
            if detection.class_name != "person":
                continue

            # Check confidence threshold
            if detection.confidence < 0.6:
                continue

            # Check alert cooldown
            if current_time - self._last_alert_time < self._alert_cooldown:
                continue

            # Create security event
            event = SecurityEvent(
                timestamp=time.time(),
                class_name=detection.class_name,
                confidence=detection.confidence,
                location=detection.center
            )

            # Save image if frame provided
            if frame is not None:
                timestamp_str = time.strftime("%Y%m%d_%H%M%S")
                image_path = (
                    f"{self.settings.SAVE_PATH}/security/"
                    f"intruder_{timestamp_str}.jpg"
                )
                try:
                    frame.save(image_path)
                    event.image_path = image_path
                except Exception as e:
                    print(f"[SECURITY] Failed to save image: {e}")

            # Log event
            self._log_event(event)

            # Trigger alarm
            self._trigger_alarm()

            events.append(event)
            self._events.append(event)
            self._last_alert_time = current_time

        return events

    def _log_event(self, event: SecurityEvent) -> None:
        """Log security event to file"""
        log_path = Path(self.settings.SAVE_PATH) / "security" / "events.log"

        timestamp_str = time.strftime(
            "%Y-%m-%d %H:%M:%S",
            time.localtime(event.timestamp)
        )

        log_entry = (
            f"{timestamp_str} | "
            f"ALERT | {event.class_name} | "
            f"confidence={event.confidence:.2f} | "
            f"location={event.location} | "
            f"image={event.image_path}\n"
        )

        with open(log_path, "a") as f:
            f.write(log_entry)

        print(f"[SECURITY] {log_entry.strip()}")

    def _trigger_alarm(self) -> None:
        """Trigger GPIO alarm (buzzer/siren)"""
        # This would interface with GPIO pins
        # For now, just print alert
        print("[SECURITY] ⚠️  ALARM TRIGGERED ⚠️")

        # Example GPIO trigger (if configured):
        # if hasattr(self, '_gpio') and self._gpio:
        #     buzzer_pin = self.settings.GPIO_PINS.get("buzzer")
        #     if buzzer_pin:
        #         self._gpio.gpio_set(buzzer_pin, 1)
        #         time.sleep(1)
        #         self._gpio.gpio_set(buzzer_pin, 0)

    def get_recent_events(self, count: int = 10) -> list[SecurityEvent]:
        """Get most recent security events"""
        return self._events[-count:]

    def get_event_count(self) -> int:
        """Get total number of security events"""
        return len(self._events)

    def clear_events(self) -> None:
        """Clear event history"""
        self._events.clear()
        print("[SECURITY] Event history cleared")

    def get_statistics(self) -> dict:
        """Get security statistics"""
        if not self._events:
            return {
                "total_events": 0,
                "armed": self._armed,
                "last_event": None
            }

        return {
            "total_events": len(self._events),
            "armed": self._armed,
            "last_event": time.strftime(
                "%Y-%m-%d %H:%M:%S",
                time.localtime(self._events[-1].timestamp)
            ),
            "events_today": sum(
                1 for e in self._events
                if time.time() - e.timestamp < 86400
            )
        }
