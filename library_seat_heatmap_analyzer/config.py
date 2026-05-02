import os
from datetime import datetime, timedelta

BASE_DIR = os.path.dirname(os.path.abspath(__file__))
DATA_DIR = os.path.join(BASE_DIR, 'data')
OUTPUT_DIR = os.path.join(BASE_DIR, 'output')

FLOORS = [1, 2, 3, 4, 5]
SEATS_PER_FLOOR = 50
TIME_SLOTS = [
    ('08:00', '10:00'),
    ('10:00', '12:00'),
    ('12:00', '14:00'),
    ('14:00', '16:00'),
    ('16:00', '18:00'),
    ('18:00', '20:00'),
    ('20:00', '22:00'),
]

START_DATE = datetime(2025, 4, 1)
END_DATE = datetime(2025, 4, 30)
NUM_DAYS = (END_DATE - START_DATE).days + 1

USAGE_PATTERNS = {
    'weekday': {
        'morning_peak': (0.85, 0.95),
        'noon': (0.40, 0.60),
        'afternoon': (0.70, 0.85),
        'evening': (0.75, 0.90),
    },
    'weekend': {
        'morning_peak': (0.60, 0.75),
        'noon': (0.50, 0.65),
        'afternoon': (0.80, 0.95),
        'evening': (0.85, 0.98),
    }
}

DEFAULT_NO_SHOW_RATE = 0.08
