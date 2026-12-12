from pathlib import Path, PurePosixPath, PureWindowsPath
import av

from transcriber.backend.models.media import (
    InvalidMediaPath,
    MEDIA_EXTENSIONS,
    MediaNotFound,
    media_file_type,
)

_cached_durations = {}

class MediaRepository:
    def __init__(self, input_dir: Path, output_dir: Path) -> None:
        self.input_dir = input_dir
        self.output_dir = output_dir

    def list_tree(self, root: Path, extension: str | None = None) -> list[dict]:
        return self._list_tree(root, root, extension)

    def _list_tree(
        self,
        root: Path,
        base_root: Path,
        extension: str | None,
    ) -> list[dict]:
        if not root.exists():
            return []

        result = []
        for path in sorted(root.iterdir(), key=lambda item: (item.is_file(), item.name.lower())):
            if path.is_dir():
                result.append(
                    {
                        "name": path.name,
                        "type": "folder",
                        "children": self._list_tree(path, base_root, extension),
                    }
                )
            elif path.is_file() and (
                path.suffix.lower() in MEDIA_EXTENSIONS
                if extension is None
                else path.suffix.lower() == extension.lower()
            ):
                node = {
                        "name": path.name,
                        "type": media_file_type(path),
                        "path": path.relative_to(base_root).as_posix(),
                    }
                if path.suffix.lower() in MEDIA_EXTENSIONS:  # Input media, not the transcription listing
                    node["duration_seconds"] = _duration_seconds(path)
                result.append(node)
        return result

    def resolve_input_media(self, value: str) -> Path:
        relative_path = self._safe_relative_path(value)
        candidate = self._resolve_within(self.input_dir, relative_path)
        if not candidate.is_file() or candidate.suffix.lower() not in MEDIA_EXTENSIONS:
            raise MediaNotFound("Media file not found")
        return candidate

    def read_transcription(self, value: str) -> str:
        relative_path = self._safe_relative_path(value)
        candidate = self._resolve_within(self.output_dir, relative_path)
        if not candidate.is_file() or candidate.suffix.lower() != ".txt":
            raise MediaNotFound("Transcription not found")
        return candidate.read_text(encoding="utf-8")

    def input_transcription_exists(self, value: str) -> bool:
        relative_path = self._safe_relative_path(value)
        output_path = (self.output_dir / relative_path).with_suffix(".txt")
        return self._resolve_within(self.output_dir, output_path.relative_to(self.output_dir)).is_file()

    @staticmethod
    def _safe_relative_path(value: str) -> Path:
        posix_path = PurePosixPath(value.replace("\\", "/"))
        windows_path = PureWindowsPath(value)
        path = Path(value)
        if (
            not value
            or path.is_absolute()
            or windows_path.is_absolute()
            or windows_path.drive
            or ".." in posix_path.parts
            or ".." in windows_path.parts
        ):
            raise InvalidMediaPath("Invalid media path")
        return path

    @staticmethod
    def _resolve_within(root: Path, relative_path: Path) -> Path:
        resolved_root = root.resolve()
        candidate = (resolved_root / relative_path).resolve()
        try:
            candidate.relative_to(resolved_root)
        except ValueError as error:
            raise InvalidMediaPath("Invalid media path") from error
        return candidate

def _duration_seconds(path: Path) -> float | None:
    if path in _cached_durations:
        return _cached_durations[path]
    with av.open(str(path)) as container:
        if container.duration is not None:
            d = container.duration / av.time_base
            _cached_durations[path] = d
            return d
    return None