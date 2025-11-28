"""
People Counter Use Case
Count people entering/exiting an area
"""

import time
from dataclasses import dataclass
from collections import deque
from src.detector import Detection
from config.settings import Settings


@dataclass
class PersonTrack:
    """Track a person's movement"""
    track_id: int
    positions: deque
    first_seen: float
    last_seen: float
    direction: str = "unknown"  # "in", "out", "unknown"


class PeopleCounter:
    """
    People counting system that:
    - Tracks people crossing a virtual line
    - Counts entries and exits
    - Provides occupancy statistics
    - Logs hourly/daily counts
    """

    def __init__(self, settings: Settings, line_position: float = 0.5):
        """
        Initialize people counter

        Args:
            settings: Application settings
            line_position: Vertical position of counting line (0.0-1.0)
        """
        self.settings = settings
        self.line_position = line_position  # Normalized Y position
        self._entry_count = 0
        self._exit_count = 0
        self._tracks: dict[int, PersonTrack] = {}
        self._next_track_id = 0
        self._position_threshold = 50  # pixels
        self._track_timeout = 2.0  # seconds
        self._hourly_counts: dict[str, dict] = {}

    def process_detections(self, detections: list[Detection]) -> dict:
        """
        Process detections and count people crossing line

        Args:
            detections: List of detected objects

        Returns:
            Dictionary with count updates
        """
        current_time = time.time()
        person_detections = [
            d for d in detections
            if d.class_name == "person" and d.confidence > 0.6
        ]

        # Update or create tracks
        active_tracks = set()
        for detection in person_detections:
            track_id = self._match_or_create_track(detection, current_time)
            if track_id is not None:
                active_tracks.add(track_id)

        # Remove stale tracks and count crossings
        crossed = self._cleanup_and_count(current_time, active_tracks)

        return {
            "entries": self._entry_count,
            "exits": self._exit_count,
            "occupancy": self._entry_count - self._exit_count,
            "current_people": len(person_detections),
            "new_crossings": crossed
        }

    def _match_or_create_track(
        self,
        detection: Detection,
        current_time: float
    ) -> int | None:
        """Match detection to existing track or create new one"""
        center_x, center_y = detection.center

        # Try to match with existing track
        for track_id, track in self._tracks.items():
            last_x, last_y = track.positions[-1]

            # Calculate distance from last position
            distance = ((center_x - last_x) ** 2 + (center_y - last_y) ** 2) ** 0.5

            if distance < self._position_threshold:
                # Update existing track
                track.positions.append((center_x, center_y))
                track.last_seen = current_time
                return track_id

        # Create new track
        track_id = self._next_track_id
        self._next_track_id += 1

        self._tracks[track_id] = PersonTrack(
            track_id=track_id,
            positions=deque([(center_x, center_y)], maxlen=10),
            first_seen=current_time,
            last_seen=current_time
        )

        return track_id

    def _cleanup_and_count(
        self,
        current_time: float,
        active_tracks: set
    ) -> int:
        """Remove stale tracks and count line crossings"""
        crossed_count = 0
        to_remove = []

        line_y = self.settings.CAMERA_HEIGHT * self.line_position

        for track_id, track in self._tracks.items():
            # Check if track is stale
            if track_id not in active_tracks:
                if current_time - track.last_seen > self._track_timeout:
                    # Track ended, check if crossed line
                    if self._check_line_crossing(track, line_y):
                        crossed_count += 1

                    to_remove.append(track_id)

        # Remove stale tracks
        for track_id in to_remove:
            del self._tracks[track_id]

        return crossed_count

    def _check_line_crossing(self, track: PersonTrack, line_y: float) -> bool:
        """
        Check if track crossed the counting line

        Args:
            track: Person track
            line_y: Y coordinate of counting line

        Returns:
            True if line was crossed
        """
        if len(track.positions) < 2:
            return False

        positions = list(track.positions)

        # Check if crossed from top to bottom (entry)
        start_y = positions[0][1]
        end_y = positions[-1][1]

        # Entry (top to bottom)
        if start_y < line_y and end_y > line_y:
            track.direction = "in"
            self._entry_count += 1
            self._log_crossing("entry", track)
            print(f"[COUNTER] Entry detected (total: {self._entry_count})")
            return True

        # Exit (bottom to top)
        elif start_y > line_y and end_y < line_y:
            track.direction = "out"
            self._exit_count += 1
            self._log_crossing("exit", track)
            print(f"[COUNTER] Exit detected (total: {self._exit_count})")
            return True

        return False

    def _log_crossing(self, direction: str, track: PersonTrack) -> None:
        """Log crossing event"""
        timestamp = time.strftime("%Y-%m-%d %H:%M:%S")
        hour_key = time.strftime("%Y-%m-%d %H:00")

        # Update hourly counts
        if hour_key not in self._hourly_counts:
            self._hourly_counts[hour_key] = {"entries": 0, "exits": 0}

        if direction == "entry":
            self._hourly_counts[hour_key]["entries"] += 1
        else:
            self._hourly_counts[hour_key]["exits"] += 1

        # Log to file
        log_path = f"{self.settings.SAVE_PATH}/people_count.log"
        with open(log_path, "a") as f:
            f.write(
                f"{timestamp} | {direction.upper()} | "
                f"track_id={track.track_id} | "
                f"entries={self._entry_count} | "
                f"exits={self._exit_count}\n"
            )

    def get_occupancy(self) -> int:
        """Get current occupancy (entries - exits)"""
        return max(0, self._entry_count - self._exit_count)

    def get_hourly_statistics(self) -> dict:
        """Get hourly counting statistics"""
        return self._hourly_counts.copy()

    def reset_counts(self) -> None:
        """Reset all counts"""
        self._entry_count = 0
        self._exit_count = 0
        self._tracks.clear()
        print("[COUNTER] Counts reset")

    def get_statistics(self) -> dict:
        """Get counting statistics"""
        return {
            "total_entries": self._entry_count,
            "total_exits": self._exit_count,
            "current_occupancy": self.get_occupancy(),
            "active_tracks": len(self._tracks),
            "hourly_data": self._hourly_counts
        }

    def set_line_position(self, position: float) -> None:
        """
        Set counting line position

        Args:
            position: Normalized Y position (0.0-1.0)
        """
        self.line_position = max(0.0, min(1.0, position))
        print(f"[COUNTER] Line position set to {self.line_position:.2f}")

    def draw_counting_line(self, frame) -> None:
        """
        Draw the counting line on frame

        Args:
            frame: Image frame to draw on
        """
        line_y = int(self.settings.CAMERA_HEIGHT * self.line_position)
        frame.draw_line(
            0, line_y,
            self.settings.CAMERA_WIDTH, line_y,
            color=(255, 0, 0),
            thickness=2
        )

        # Draw count text
        text = f"In: {self._entry_count}  Out: {self._exit_count}  Occupancy: {self.get_occupancy()}"
        frame.draw_string(10, line_y - 25, text, color=(255, 0, 0))
