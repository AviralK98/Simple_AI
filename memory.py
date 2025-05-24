# memory.py
class Memory:
    def __init__(self):
        self.buffer = []

    def add(self, item):
        self.buffer.append(item)
        if len(self.buffer) > 20:
            self.buffer.pop(0)

    def get_context(self, n=5):
        return "\n".join(self.buffer[-n:])
