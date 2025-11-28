"""
Parking Monitor Use Case
Monitor parking spaces and detect availability
"""

import time
from dataclasses import dataclass
from src.detector import Detection
from config.settings import Settings


@dataclass
class ParkingSpace:
    """Represents a parking space"""
    space_id: int
    x: int  # Top-left X
    y: int  # Top-left Y
    width: int
    height: int
    occupied: bool = False
    last_change: float = 0.0
    vehicle_type: str = ""


class ParkingMonitor:
    """
    Parking lot monitoring system that:
    - Monitors defined parking spaces
    - Detects vehicle presence
    - Tracks occupancy statistics
    - Provides availability information
    """

    def __init__(self, settings: Settings):
        self.settings = settings
        self._spaces: dict[int, ParkingSpace] = {}
        self._next_space_id = 1
        self._occupancy_history: list[dict] = []
        self._vehicle_classes = ["car", "truck", "bus", "motorcycle"]

    def add_parking_space(
        self,
        x: int,
        y: int,
        width: int,
        height: int
    ) -> int:
        """
        Add a parking space to monitor

        Args:
            x, y: Top-left corner coordinates
            width, height: Space dimensions

        Returns:
            Space ID
        """
        space_id = self._next_space_id
        self._next_space_id += 1

        space = ParkingSpace(
            space_id=space_id,
            x=x,
            y=y,
            width=width,
            height=height,
            last_change=time.time()
        )

        self._spaces[space_id] = space
        print(f"[PARKING] Space {space_id} added at ({x},{y})")

        return space_id

    def remove_parking_space(self, space_id: int) -> bool:
        """Remove a parking space"""
        if space_id in self._spaces:
            del self._spaces[space_id]
            print(f"[PARKING] Space {space_id} removed")
            return True
        return False

    def process_detections(self, detections: list[Detection]) -> dict:
        """
        Process detections to update parking space status

        Args:
            detections: List of detected objects

        Returns:
            Dictionary with parking status
        """
        current_time = time.time()

        # Filter vehicle detections
        vehicle_detections = [
            d for d in detections
            if d.class_name in self._vehicle_classes
            and d.confidence > 0.5
        ]

        # Update each space
        changes = []
        for space in self._spaces.values():
            previous_state = space.occupied
            space.occupied = self._check_space_occupied(
                space,
                vehicle_detections
            )

            # Record state changes
            if space.occupied != previous_state:
                space.last_change = current_time
                changes.append({
                    "space_id": space.space_id,
                    "occupied": space.occupied,
                    "vehicle_type": space.vehicle_type
                })

                status = "OCCUPIED" if space.occupied else "VACANT"
                print(f"[PARKING] Space {space.space_id}: {status}")

        # Record occupancy snapshot
        if changes:
            self._record_occupancy(current_time)

        return {
            "total_spaces": len(self._spaces),
            "occupied": sum(1 for s in self._spaces.values() if s.occupied),
            "available": sum(1 for s in self._spaces.values() if not s.occupied),
            "changes": changes
        }

    def _check_space_occupied(
        self,
        space: ParkingSpace,
        detections: list[Detection]
    ) -> bool:
        """
        Check if a parking space is occupied by any vehicle

        Args:
            space: Parking space to check
            detections: List of vehicle detections

        Returns:
            True if occupied
        """
        space_center_x = space.x + space.width // 2
        space_center_y = space.y + space.height // 2

        for detection in detections:
            det_center_x, det_center_y = detection.center

            # Check if vehicle center is within parking space
            if (space.x <= det_center_x <= space.x + space.width and
                space.y <= det_center_y <= space.y + space.height):

                space.vehicle_type = detection.class_name
                return True

            # Also check if detection overlaps significantly with space
            overlap = self._calculate_overlap(space, detection)
            if overlap > 0.3:  # 30% overlap threshold
                space.vehicle_type = detection.class_name
                return True

        space.vehicle_type = ""
        return False

    def _calculate_overlap(
        self,
        space: ParkingSpace,
        detection: Detection
    ) -> float:
        """
        Calculate overlap ratio between space and detection

        Returns:
            Overlap ratio (0.0 to 1.0)
        """
        # Calculate intersection rectangle
        x1 = max(space.x, detection.x)
        y1 = max(space.y, detection.y)
        x2 = min(space.x + space.width, detection.x + detection.width)
        y2 = min(space.y + space.height, detection.y + detection.height)

        if x2 < x1 or y2 < y1:
            return 0.0  # No overlap

        intersection_area = (x2 - x1) * (y2 - y1)
        space_area = space.width * space.height

        return intersection_area / space_area

    def _record_occupancy(self, timestamp: float) -> None:
        """Record current occupancy state"""
        record = {
            "timestamp": timestamp,
            "time_str": time.strftime("%Y-%m-%d %H:%M:%S"),
            "occupied": sum(1 for s in self._spaces.values() if s.occupied),
            "total": len(self._spaces)
        }

        self._occupancy_history.append(record)

        # Keep only last 1000 records
        if len(self._occupancy_history) > 1000:
            self._occupancy_history = self._occupancy_history[-1000:]

        # Log to file
        log_path = f"{self.settings.SAVE_PATH}/parking_log.txt"
        with open(log_path, "a") as f:
            f.write(
                f"{record['time_str']} | "
                f"Occupied: {record['occupied']}/{record['total']}\n"
            )

    def get_space_status(self, space_id: int) -> dict | None:
        """Get status of a specific parking space"""
        space = self._spaces.get(space_id)
        if not space:
            return None

        return {
            "space_id": space.space_id,
            "occupied": space.occupied,
            "vehicle_type": space.vehicle_type,
            "last_change": time.strftime(
                "%Y-%m-%d %H:%M:%S",
                time.localtime(space.last_change)
            )
        }

    def get_all_spaces(self) -> list[dict]:
        """Get status of all parking spaces"""
        return [
            self.get_space_status(space_id)
            for space_id in self._spaces.keys()
        ]

    def get_statistics(self) -> dict:
        """Get parking statistics"""
        if not self._spaces:
            return {
                "total_spaces": 0,
                "occupied": 0,
                "available": 0,
                "occupancy_rate": 0.0
            }

        occupied = sum(1 for s in self._spaces.values() if s.occupied)
        total = len(self._spaces)

        return {
            "total_spaces": total,
            "occupied": occupied,
            "available": total - occupied,
            "occupancy_rate": (occupied / total * 100) if total > 0 else 0.0,
            "vehicle_types": {
                vtype: sum(
                    1 for s in self._spaces.values()
                    if s.occupied and s.vehicle_type == vtype
                )
                for vtype in self._vehicle_classes
            }
        }

    def draw_parking_spaces(self, frame) -> None:
        """
        Draw parking spaces on frame with status colors

        Args:
            frame: Image frame to draw on
        """
        for space in self._spaces.values():
            # Color: Red if occupied, Green if vacant
            color = (255, 0, 0) if space.occupied else (0, 255, 0)

            # Draw rectangle
            frame.draw_rect(
                space.x,
                space.y,
                space.width,
                space.height,
                color=color,
                thickness=2
            )

            # Draw space ID
            text = f"#{space.space_id}"
            if space.occupied:
                text += f" ({space.vehicle_type})"

            frame.draw_string(
                space.x + 5,
                space.y + 5,
                text,
                color=color
            )

    def load_spaces_from_config(self, config: list[dict]) -> None:
        """
        Load parking spaces from configuration

        Args:
            config: List of space configurations
                [{"x": 10, "y": 20, "width": 100, "height": 150}, ...]
        """
        for space_config in config:
            self.add_parking_space(
                x=space_config["x"],
                y=space_config["y"],
                width=space_config["width"],
                height=space_config["height"]
            )

        print(f"[PARKING] Loaded {len(config)} parking spaces")

    def export_occupancy_history(self, filepath: str) -> None:
        """Export occupancy history to CSV file"""
        import csv

        with open(filepath, "w", newline="") as f:
            writer = csv.DictWriter(
                f,
                fieldnames=["timestamp", "time_str", "occupied", "total"]
            )
            writer.writeheader()
            writer.writerows(self._occupancy_history)

        print(f"[PARKING] Occupancy history exported to {filepath}")
