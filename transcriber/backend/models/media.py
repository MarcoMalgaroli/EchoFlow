from pathlib import Path


VIDEO_EXTENSIONS = frozenset({".mp4", ".mov", ".avi", ".mkv"})
AUDIO_EXTENSIONS = frozenset({".mp3", ".wav"})
MEDIA_EXTENSIONS = VIDEO_EXTENSIONS | AUDIO_EXTENSIONS


class InvalidMediaPath(ValueError):
    pass


class MediaNotFound(FileNotFoundError):
    pass


def media_file_type(path: Path) -> str:
    suffix = path.suffix.lower()
    if suffix in VIDEO_EXTENSIONS:
        return "file/video"
    if suffix in AUDIO_EXTENSIONS:
        return "file/audio"
    if suffix == ".txt":
        return "file/text"
    return "file"
