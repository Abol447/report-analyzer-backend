from pathlib import Path


class FileManager:
    def __init__(self, base_dir: str):
        self.base_dir = Path(base_dir)
        self.base_dir.mkdir(parents=True, exist_ok=True)

    def save(self, filename: str, content: bytes) -> Path:
        file_path = self.base_dir / filename
        file_path.write_bytes(content)
        return file_path

    def read(self, filename: str) -> bytes:
        file_path = self.base_dir / filename

        if not file_path.exists():
            raise FileNotFoundError(f"File not found: {filename}")

        return file_path.read_bytes()

    def remove(self, filename: str) -> bool:
        file_path = self.base_dir / filename

        if not file_path.exists():
            return False

        file_path.unlink()
        return True
