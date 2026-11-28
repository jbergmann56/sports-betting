"""Compatibility helper for recovered feature engine: require timezone-aware inputs."""
from datetime import datetime, timezone

def utc(value):
    d=datetime.fromisoformat(str(value).replace('Z','+00:00'))
    if d.tzinfo is None: raise ValueError('Timezone-aware timestamp required')
    return d.astimezone(timezone.utc)
