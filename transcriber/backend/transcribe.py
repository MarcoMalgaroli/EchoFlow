from copy import deepcopy
from pathlib import Path
import os
import sysconfig
from typing import Callable
import tomllib

from tqdm import tqdm

# https://huggingface.co/openai/whisper-large-v3

# ============================================================
# PROJECT CONFIGURATION
# ============================================================

PROJECT_DIR = Path(__file__).resolve().parents[2]
INPUT_DIR = PROJECT_DIR / "input"
OUTPUT_DIR = PROJECT_DIR / "output"

CONFIG_FILENAME = "transcription.toml"

MODEL_NAME = "large-v3"

MEDIA_EXTENSIONS = {".mp4", ".mkv", ".avi", ".mov", ".webm",
                    ".mp3", ".wav", ".m4a", ".flac", ".ogg",
                    ".opus", ".aac"}

DEVICE = os.getenv("WHISPER_DEVICE", "cuda")
COMPUTE_TYPE = os.getenv(
    "WHISPER_COMPUTE_TYPE",
    "float16" if DEVICE == "cuda" else "int8",
)


# ============================================================
# DEFAULT TRANSCRIPTION CONFIGURATION
# ============================================================

DEFAULT_CONFIG = {
    "transcription": {
        "language": None,
        "initial_prompt": "",
        "options": {
            "beam_size": 5,
            "temperature": 0.0,
            "condition_on_previous_text": True,
            "vad_filter": True,
            "vad_parameters": {
                "min_silence_duration_ms": 500,
                "speech_pad_ms": 200,
            },
            "word_timestamps": False,
        },
    },
}

# ============================================================
# NVIDIA DLL CONFIGURATION (WINDOWS)
# ============================================================

_dll_directory_handles = []

if DEVICE == "cuda" and os.name == "nt":
    print("Loading NVIDIA DLL libraries...")
    site_packages = Path(sysconfig.get_paths()["purelib"])

    dll_dirs = [
        site_packages / "nvidia" / "cublas" / "bin",
        site_packages / "nvidia" / "cudnn" / "bin",
    ]
    for dll_dir in dll_dirs:
        if dll_dir.exists():
            _dll_directory_handles.append(
                os.add_dll_directory(str(dll_dir))
            )
    print("NVIDIA DLL libraries loaded.")


from faster_whisper import WhisperModel


# ============================================================
# CONFIGURATION HELPERS
# ============================================================

def deep_merge(base: dict, override: dict) -> dict:
    """Recursively merge two dictionaries."""

    result = deepcopy(base)

    for key, value in override.items():
        if (
            key in result
            and isinstance(result[key], dict)
            and isinstance(value, dict)
        ):
            result[key] = deep_merge(result[key], value)
        else:
            result[key] = deepcopy(value)

    return result


def load_config(media_path: Path) -> dict:
    """
    Load the nearest transcription.toml files.

    Configuration precedence:
        1. Default Python configuration
        2. INPUT_DIR configuration
        3. Parent directory configurations
        4. Nearest directory configuration
    """

    media_path = media_path.resolve()
    root_dir = INPUT_DIR.resolve()

    if root_dir not in media_path.parents:
        raise ValueError(
            f"Media file is outside INPUT_DIR: {media_path}"
        )

    config_paths = []
    current_dir = media_path.parent

    while True:
        config_path = current_dir / CONFIG_FILENAME

        if config_path.is_file():
            config_paths.append(config_path)

        if current_dir == root_dir:
            break

        current_dir = current_dir.parent

    config = deepcopy(DEFAULT_CONFIG)

    # Apply configurations from the root to the nearest directory.
    for config_path in reversed(config_paths):
        print(f"Loading configuration: {config_path}")

        with config_path.open("rb") as file:
            file_config = tomllib.load(file)

        if "transcription" not in file_config:
            raise ValueError(
                f"Missing [transcription] section in {config_path}"
            )

        config = deep_merge(config, file_config)

    validate_config(config)
    return config["transcription"]

def validate_config(config: dict) -> None:
    """Validate the transcription configuration."""

    transcription = config.get("transcription")

    if not isinstance(transcription, dict):
        raise ValueError("Invalid transcription configuration.")

    allowed_transcription_keys = {
        "language",
        "initial_prompt",
        "options",
    }

    unknown_keys = set(transcription) - allowed_transcription_keys

    if unknown_keys:
        raise ValueError(
            f"Unknown transcription settings: {unknown_keys}"
        )

    language = transcription.get("language")
    prompt = transcription.get("initial_prompt")
    options = transcription.get("options")

    if language is not None and (not isinstance(language, str) or not language.strip()):
        raise ValueError("Invalid transcription language.")

    if not isinstance(prompt, str):
        raise ValueError("initial_prompt must be a string.")

    if not isinstance(options, dict):
        raise ValueError("transcription.options must be a table.")

    allowed_options = set(DEFAULT_CONFIG["transcription"]["options"])

    unknown_options = set(options) - allowed_options

    if unknown_options:
        raise ValueError(
            f"Unknown Whisper options: {unknown_options}"
        )


# ============================================================
# TIMESTAMP FORMATTING
# ============================================================
def format_timestamp(seconds: float) -> str:
    """Return a timestamp in HH:MM:SS.ss format."""
    total_centiseconds = round(seconds * 100)

    total_seconds, centiseconds = divmod(
        total_centiseconds,
        100,
    )
    hours, remainder = divmod(total_seconds, 3600)
    minutes, whole_seconds = divmod(remainder, 60)

    return (
        f"{hours:02}:"
        f"{minutes:02}:"
        f"{whole_seconds:02}."
        f"{centiseconds:02}"
    )


# ============================================================
# TRANSCRIPTION
# ============================================================

def transcribe_file(
    model: WhisperModel,
    media_path: Path,
    progress_callback: Callable[[float, float], None] | None = None,
) -> str:
    """Transcribe one video and return its timestamped text."""
    
    config = load_config(media_path)

    print(f"Using configuration: {config}")

    options = config["options"]

    segments, info = model.transcribe(
        str(media_path),
        language=config["language"],
        task="transcribe",
        initial_prompt=config["initial_prompt"],
        **options,
    )

    total_duration = round(info.duration or 0.0, 2)
    lines = []

    with tqdm(
        total=total_duration,
        unit="s",
        bar_format="{l_bar}{bar}| {n:.1f}/{total:.1f}s [{elapsed}<{remaining}]",
    ) as pbar:
        last_pos = 0.0
        if progress_callback is not None:
            progress_callback(last_pos, total_duration)

        for segment in segments:
            text = segment.text.strip()

            if text:
                start = format_timestamp(segment.start)
                end = format_timestamp(segment.end)
                lines.append(f"[{start} - {end}] {text}")
            
            current_pos = min(total_duration, round(segment.end, 2))

            if current_pos > last_pos:
                pbar.update(current_pos - last_pos)
                last_pos = current_pos

                if progress_callback is not None:
                    progress_callback(last_pos, total_duration)

        if last_pos < total_duration:
            pbar.update(total_duration - last_pos)

            if progress_callback is not None:
                progress_callback(total_duration, total_duration)

    return "\n".join(lines)


# ============================================================
# FILE MANAGEMENT
# ============================================================

def output_path_for(media_path: Path) -> Path:
    """Return the mirrored output path for a video inside INPUT_DIR."""
    relative_path = media_path.resolve().relative_to(INPUT_DIR.resolve())
    return (OUTPUT_DIR / relative_path).with_suffix(".txt")


def transcribe_and_save(
    model: WhisperModel,
    media_path: Path,
    progress_callback: Callable[[float, float], None] | None = None,
) -> Path:
    """Transcribe a video and save its text in the mirrored output tree."""
    output_path = output_path_for(media_path)
    output_path.parent.mkdir(parents=True, exist_ok=True)
    
    output_path.write_text(
        transcribe_file(model, media_path, progress_callback) + "\n",
        encoding="utf-8",
    )
    return output_path


# ============================================================
# MODEL LOADING
# ============================================================

def load_model() -> WhisperModel:
    """Load Whisper Large-v3, falling back to CPU when CUDA is unavailable."""
    print(f"Loading Whisper model {MODEL_NAME} on {DEVICE.upper()} using {COMPUTE_TYPE}...")
    try:
        model = WhisperModel(
            MODEL_NAME,
            device=DEVICE,
            compute_type=COMPUTE_TYPE,
        )
        actual_device = DEVICE
    except RuntimeError as error:
        if DEVICE != "cuda":
            raise

        print(f"CUDA model loading failed: {error}")
        print("Retrying with the CPU configuration.")
        model = WhisperModel(
            MODEL_NAME,
            device="cpu",
            compute_type="int8",
        )
        actual_device = "cpu"

    print(f"Model loaded successfully on {actual_device.upper()}.")
    return model


# ============================================================
# MAIN
# ============================================================

def main() -> None:
    INPUT_DIR.mkdir(parents=True, exist_ok=True)
    OUTPUT_DIR.mkdir(parents=True, exist_ok=True)

    media_files = sorted(
        path
        for path in INPUT_DIR.rglob("*")
        if path.is_file() and path.suffix.lower() in MEDIA_EXTENSIONS
    )

    if not media_files:
        print(f"No media files found in {INPUT_DIR}.")
        return

    model = load_model()

    for index, media_path in enumerate(media_files, start=1):
        output_path = output_path_for(media_path)
        if output_path.exists():
            print(
                f"[{index}/{len(media_files)}] Skipping {media_path.name}: "
                f"{output_path.name} already exists."
            )
            continue

        try:
            print(f"[{index}/{len(media_files)}] Transcribing {media_path.name}...")
            transcribe_and_save(model, media_path)
            print(f"Saved {output_path.name}.")
        except Exception as error:
            print(f"Error occurred while processing {media_path.name}: {error}")
            continue

    print("Transcription completed.")


if __name__ == "__main__":
    main()
