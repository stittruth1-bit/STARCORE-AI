import json
from pathlib import Path
from config import DATA_DIR

class StarcoreMemory:
    def __init__(self):
        self.path = Path(DATA_DIR) / "memory.json"
        self.path.parent.mkdir(parents=True, exist_ok=True)
        self.items = self._load()

    def _load(self):
        if not self.path.exists():
            return []
        try:
            data = json.loads(self.path.read_text(encoding="utf-8"))
            return data if isinstance(data, list) else []
        except (json.JSONDecodeError, OSError):
            return []

    def _save(self):
        self.path.write_text(
            json.dumps(self.items, indent=2, ensure_ascii=False),
            encoding="utf-8"
        )

    def add(self, role, content):
        self.items.append({"role": role, "content": content})
        self.items = self.items[-200:]
        self._save()

    def recent(self, count=30):
        return self.items[-count:]

    def clear(self):
        self.items = []
        self._save()
