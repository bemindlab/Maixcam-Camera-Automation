"""
Use Cases - Pre-configured automation scenarios
"""

from .security_monitor import SecurityMonitor
from .people_counter import PeopleCounter
from .parking_monitor import ParkingMonitor
from .quality_inspector import QualityInspector

__all__ = [
    'SecurityMonitor',
    'PeopleCounter',
    'ParkingMonitor',
    'QualityInspector'
]
