#!/usr/bin/env python3
"""HTTP header parser and builder."""

class Headers:
    def __init__(self, headers=None):
        self._headers = []
        if headers:
            for k, v in (headers.items() if isinstance(headers, dict) else headers):
                self.add(k, v)

    def add(self, name, value):
        self._headers.append((name, str(value)))

    def get(self, name, default=None):
        name_lower = name.lower()
        for k, v in self._headers:
            if k.lower() == name_lower:
                return v
        return default

    def get_all(self, name):
        name_lower = name.lower()
        return [v for k, v in self._headers if k.lower() == name_lower]

    def set(self, name, value):
        name_lower = name.lower()
        self._headers = [(k, v) for k, v in self._headers if k.lower() != name_lower]
        self.add(name, value)

    def remove(self, name):
        name_lower = name.lower()
        self._headers = [(k, v) for k, v in self._headers if k.lower() != name_lower]

    def items(self):
        return list(self._headers)

    def __contains__(self, name):
        return self.get(name) is not None

    def __len__(self):
        return len(self._headers)

    def serialize(self):
        return "\r\n".join(f"{k}: {v}" for k, v in self._headers)

    @classmethod
    def parse(cls, raw):
        headers = cls()
        for line in raw.split("\r\n"):
            if ": " in line:
                k, v = line.split(": ", 1)
                headers.add(k, v)
        return headers

    def content_type(self):
        ct = self.get("Content-Type", "")
        parts = ct.split(";")
        mime = parts[0].strip()
        params = {}
        for p in parts[1:]:
            if "=" in p:
                k, v = p.strip().split("=", 1)
                params[k.strip()] = v.strip().strip('"')
        return mime, params

if __name__ == "__main__":
    h = Headers({"Content-Type": "application/json", "Accept": "text/html"})
    print(h.serialize())

def test():
    h = Headers()
    h.add("Content-Type", "application/json")
    h.add("Accept", "text/html")
    h.add("Accept", "application/json")
    assert h.get("content-type") == "application/json"
    assert len(h.get_all("Accept")) == 2
    assert "Content-Type" in h
    assert len(h) == 3
    # Set (replace)
    h.set("Accept", "*/\x2a")
    assert len(h.get_all("Accept")) == 1
    # Remove
    h.remove("Accept")
    assert "Accept" not in h
    # Serialize
    s = h.serialize()
    assert "Content-Type: application/json" in s
    # Parse
    raw = "Content-Type: text/html; charset=utf-8\r\nX-Custom: value"
    h2 = Headers.parse(raw)
    assert h2.get("X-Custom") == "value"
    mime, params = h2.content_type()
    assert mime == "text/html"
    assert params.get("charset") == "utf-8"
    print("  http_header: ALL TESTS PASSED")
