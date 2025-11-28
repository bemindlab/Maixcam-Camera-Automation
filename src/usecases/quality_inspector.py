"""
Quality Inspector Use Case
Automated visual quality inspection for manufacturing
"""

import time
from dataclasses import dataclass
from pathlib import Path
from src.detector import Detection
from config.settings import Settings


@dataclass
class InspectionResult:
    """Inspection result record"""
    timestamp: float
    result: str  # "pass", "fail", "defect"
    defect_type: str
    confidence: float
    image_path: str = ""
    location: tuple[int, int] = (0, 0)


class QualityInspector:
    """
    Automated quality inspection system that:
    - Detects defects in products
    - Classifies defect types
    - Logs inspection results
    - Saves images of defective items
    - Provides quality statistics
    """

    def __init__(
        self,
        settings: Settings,
        defect_classes: list[str] = None
    ):
        """
        Initialize quality inspector

        Args:
            settings: Application settings
            defect_classes: List of defect class names to detect
        """
        self.settings = settings
        self.defect_classes = defect_classes or ["defect", "scratch", "crack"]
        self._results: list[InspectionResult] = []
        self._pass_count = 0
        self._fail_count = 0
        self._defect_count = 0
        self._setup_directories()

    def _setup_directories(self) -> None:
        """Create necessary directories"""
        Path(self.settings.SAVE_PATH).mkdir(parents=True, exist_ok=True)
        Path(self.settings.SAVE_PATH, "quality").mkdir(exist_ok=True)
        Path(self.settings.SAVE_PATH, "quality", "pass").mkdir(exist_ok=True)
        Path(self.settings.SAVE_PATH, "quality", "fail").mkdir(exist_ok=True)

    def inspect(
        self,
        detections: list[Detection],
        frame=None,
        save_images: bool = True
    ) -> InspectionResult:
        """
        Perform quality inspection on current frame

        Args:
            detections: List of detected objects
            frame: Current camera frame
            save_images: Whether to save inspection images

        Returns:
            InspectionResult
        """
        current_time = time.time()

        # Check for defects
        defects = [
            d for d in detections
            if d.class_name in self.defect_classes
            and d.confidence > 0.5
        ]

        if defects:
            # Defect found
            main_defect = max(defects, key=lambda d: d.confidence)

            result = InspectionResult(
                timestamp=current_time,
                result="fail",
                defect_type=main_defect.class_name,
                confidence=main_defect.confidence,
                location=main_defect.center
            )

            self._fail_count += 1
            self._defect_count += len(defects)

            # Save defect image
            if save_images and frame is not None:
                image_path = self._save_inspection_image(
                    frame,
                    "fail",
                    main_defect.class_name
                )
                result.image_path = image_path

            print(
                f"[INSPECTOR] FAIL - {main_defect.class_name} "
                f"(confidence: {main_defect.confidence:.0%})"
            )

        else:
            # No defects detected - pass
            result = InspectionResult(
                timestamp=current_time,
                result="pass",
                defect_type="none",
                confidence=1.0
            )

            self._pass_count += 1

            # Optionally save pass images (for verification)
            if save_images and frame is not None and self._pass_count % 10 == 0:
                # Save every 10th pass for sampling
                image_path = self._save_inspection_image(frame, "pass")
                result.image_path = image_path

        # Log result
        self._log_result(result)
        self._results.append(result)

        return result

    def _save_inspection_image(
        self,
        frame,
        result: str,
        defect_type: str = ""
    ) -> str:
        """Save inspection image"""
        timestamp_str = time.strftime("%Y%m%d_%H%M%S_%f")[:-3]

        if result == "fail":
            filename = f"fail_{defect_type}_{timestamp_str}.jpg"
            filepath = f"{self.settings.SAVE_PATH}/quality/fail/{filename}"
        else:
            filename = f"pass_{timestamp_str}.jpg"
            filepath = f"{self.settings.SAVE_PATH}/quality/pass/{filename}"

        try:
            frame.save(filepath)
            return filepath
        except Exception as e:
            print(f"[INSPECTOR] Failed to save image: {e}")
            return ""

    def _log_result(self, result: InspectionResult) -> None:
        """Log inspection result"""
        log_path = Path(self.settings.SAVE_PATH) / "quality" / "inspection_log.txt"

        timestamp_str = time.strftime(
            "%Y-%m-%d %H:%M:%S",
            time.localtime(result.timestamp)
        )

        log_entry = (
            f"{timestamp_str} | "
            f"{result.result.upper()} | "
            f"defect={result.defect_type} | "
            f"confidence={result.confidence:.2f} | "
            f"location={result.location} | "
            f"image={result.image_path}\n"
        )

        with open(log_path, "a") as f:
            f.write(log_entry)

    def get_statistics(self) -> dict:
        """Get inspection statistics"""
        total = self._pass_count + self._fail_count

        if total == 0:
            return {
                "total_inspections": 0,
                "pass_count": 0,
                "fail_count": 0,
                "pass_rate": 0.0,
                "fail_rate": 0.0,
                "defect_count": 0
            }

        return {
            "total_inspections": total,
            "pass_count": self._pass_count,
            "fail_count": self._fail_count,
            "pass_rate": (self._pass_count / total) * 100,
            "fail_rate": (self._fail_count / total) * 100,
            "defect_count": self._defect_count,
            "defects_per_fail": (
                self._defect_count / self._fail_count
                if self._fail_count > 0 else 0
            )
        }

    def get_defect_breakdown(self) -> dict:
        """Get breakdown of defect types"""
        defect_counts = {}

        for result in self._results:
            if result.result == "fail":
                defect_type = result.defect_type
                defect_counts[defect_type] = defect_counts.get(defect_type, 0) + 1

        return defect_counts

    def get_recent_results(self, count: int = 10) -> list[InspectionResult]:
        """Get most recent inspection results"""
        return self._results[-count:]

    def reset_statistics(self) -> None:
        """Reset inspection statistics"""
        self._pass_count = 0
        self._fail_count = 0
        self._defect_count = 0
        self._results.clear()
        print("[INSPECTOR] Statistics reset")

    def set_defect_classes(self, classes: list[str]) -> None:
        """
        Set defect classes to detect

        Args:
            classes: List of defect class names
        """
        self.defect_classes = classes
        print(f"[INSPECTOR] Defect classes set to: {classes}")

    def export_results(self, filepath: str) -> None:
        """
        Export inspection results to CSV

        Args:
            filepath: Output CSV file path
        """
        import csv

        with open(filepath, "w", newline="") as f:
            fieldnames = [
                "timestamp",
                "time_str",
                "result",
                "defect_type",
                "confidence",
                "location_x",
                "location_y",
                "image_path"
            ]

            writer = csv.DictWriter(f, fieldnames=fieldnames)
            writer.writeheader()

            for result in self._results:
                writer.writerow({
                    "timestamp": result.timestamp,
                    "time_str": time.strftime(
                        "%Y-%m-%d %H:%M:%S",
                        time.localtime(result.timestamp)
                    ),
                    "result": result.result,
                    "defect_type": result.defect_type,
                    "confidence": f"{result.confidence:.4f}",
                    "location_x": result.location[0],
                    "location_y": result.location[1],
                    "image_path": result.image_path
                })

        print(f"[INSPECTOR] Results exported to {filepath}")

    def get_quality_trend(self, hours: int = 24) -> list[dict]:
        """
        Get quality trend over specified hours

        Args:
            hours: Number of hours to analyze

        Returns:
            List of hourly statistics
        """
        cutoff_time = time.time() - (hours * 3600)
        recent_results = [
            r for r in self._results
            if r.timestamp > cutoff_time
        ]

        # Group by hour
        hourly_data = {}
        for result in recent_results:
            hour_key = time.strftime(
                "%Y-%m-%d %H:00",
                time.localtime(result.timestamp)
            )

            if hour_key not in hourly_data:
                hourly_data[hour_key] = {"pass": 0, "fail": 0}

            if result.result == "pass":
                hourly_data[hour_key]["pass"] += 1
            else:
                hourly_data[hour_key]["fail"] += 1

        # Convert to list
        trend = []
        for hour, counts in sorted(hourly_data.items()):
            total = counts["pass"] + counts["fail"]
            trend.append({
                "hour": hour,
                "pass": counts["pass"],
                "fail": counts["fail"],
                "total": total,
                "pass_rate": (counts["pass"] / total * 100) if total > 0 else 0
            })

        return trend

    def trigger_alarm_on_threshold(self, fail_threshold: int = 5) -> bool:
        """
        Check if consecutive failures exceed threshold

        Args:
            fail_threshold: Number of consecutive failures to trigger alarm

        Returns:
            True if alarm should be triggered
        """
        if len(self._results) < fail_threshold:
            return False

        # Check last N results
        recent = self._results[-fail_threshold:]
        consecutive_fails = all(r.result == "fail" for r in recent)

        if consecutive_fails:
            print(
                f"[INSPECTOR] ⚠️  ALARM: {fail_threshold} consecutive failures!"
            )
            return True

        return False
