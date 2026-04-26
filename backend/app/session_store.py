from collections import defaultdict


class SessionStore:
    def __init__(self) -> None:
        self._store: dict[str, list[dict[str, str]]] = defaultdict(list)

    def append(self, session_id: str, role: str, content: str) -> None:
        self._store[session_id].append({"role": role, "content": content})
        self._store[session_id] = self._store[session_id][-8:]

    def get(self, session_id: str) -> list[dict[str, str]]:
        return self._store.get(session_id, [])

