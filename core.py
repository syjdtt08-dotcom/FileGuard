"""Read-only file integrity monitoring engine."""
import hashlib
from pathlib import Path
from collections import deque
import time

def snapshot(root):
    result = {}
    for p in Path(root).rglob('*'):
        if p.is_symlink() or not p.is_file():
            continue
        try:
            with p.open('rb') as f:
                h = hashlib.sha256()
                for chunk in iter(lambda: f.read(65536), b''):
                    h.update(chunk)
            result[p.relative_to(root).as_posix()] = h.hexdigest()
        except OSError:
            raise RuntimeError(f'Cannot read: {p}')
    return result

def compare(old, new):
    return [(k, 'CREATED' if k not in old else 'DELETED' if k not in new else 'MODIFIED', old.get(k,''), new.get(k,'')) for k in sorted(old.keys() | new.keys()) if old.get(k) != new.get(k)]

class Monitor:
    def __init__(self, root):
        self.root = Path(root).resolve()
        self.baseline = self.previous = snapshot(self.root)
        self.events = []
        self.recent = deque()
    def scan(self):
        if not self.root.is_dir():
            raise RuntimeError('Monitoring directory unavailable')
        current = snapshot(self.root)
        now = time.time()
        changes = compare(self.previous, current)
        for event in changes:
            self.events.append((now, *event))
            self.recent.append((now,event[0]))
        self.previous = current
        while self.recent and self.recent[0][0] < now-30:
            self.recent.popleft()
        count = len({p for _,p in self.recent})
        return min(100,count*10), compare(self.baseline,current)
