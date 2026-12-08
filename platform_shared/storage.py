"""Private filesystem storage adapter with magic-byte validation, bomb protection, and path confinement."""

from __future__ import annotations

import hashlib
import io
import os
import tempfile
import uuid
from dataclasses import dataclass
from pathlib import Path

from PIL import Image, UnidentifiedImageError

from platform_shared.security import sanitize_filename

ALLOWED_FORMATS = {
    "JPEG": ("image/jpeg", ".jpg"),
    "PNG": ("image/png", ".png"),
}


class UploadValidationError(ValueError):
    """Raised when uploaded file violates format, integrity, size, or dimension rules."""

    def __init__(self, code: str, message: str, status_code: int = 400):
        super().__init__(message)
        self.code = code
        self.message = message
        self.status_code = status_code


@dataclass(frozen=True)
class StoredImageInfo:
    storage_key: str
    mime_type: str
    file_size_bytes: int
    width: int
    height: int
    image_sha256: str
    sanitized_filename: str


def _has_valid_magic_bytes(data: bytes) -> bool:
    if len(data) < 12:
        return False
    is_jpeg = data[:3] == b"\xff\xd8\xff"
    is_png = data[:8] == b"\x89PNG\r\n\x1a\n"
    return is_jpeg or is_png


class LocalPrivateStorage:
    """Private filesystem storage adapter preventing direct public access or path traversal."""

    def __init__(self, root: Path):
        self.root = root.resolve()
        self.root.mkdir(parents=True, exist_ok=True)

    def resolve_safe_path(self, storage_key: str) -> Path:
        if not storage_key or storage_key.startswith("/") or ".." in Path(storage_key).parts:
            raise UploadValidationError("INVALID_STORAGE_KEY", "Invalid artifact reference.", 400)
        resolved = (self.root / storage_key).resolve()
        if not resolved.is_relative_to(self.root):
            raise UploadValidationError("PATH_TRAVERSAL_BLOCKED", "Invalid artifact path.", 403)
        return resolved

    def _atomic_write(self, target_path: Path, data: bytes) -> None:
        target_path.parent.mkdir(parents=True, exist_ok=True)
        fd, tmp_name = tempfile.mkstemp(dir=str(target_path.parent), prefix=".tmp_")
        tmp_path = Path(tmp_name)
        try:
            with os.fdopen(fd, "wb") as handle:
                handle.write(data)
                handle.flush()
                os.fsync(handle.fileno())
            os.replace(tmp_path, target_path)
        except Exception:
            if tmp_path.exists():
                tmp_path.unlink(missing_ok=True)
            raise

    def validate_and_store_upload(
        self,
        data: bytes,
        original_filename: str,
        organization_id: uuid.UUID,
        max_bytes: int,
        max_pixels: int,
    ) -> StoredImageInfo:
        if not data:
            raise UploadValidationError("EMPTY_UPLOAD", "Uploaded file is empty.", 400)
        if len(data) > max_bytes:
            raise UploadValidationError(
                "FILE_TOO_LARGE",
                f"File exceeds maximum allowed size of {max_bytes // (1024 * 1024)} MB.",
                413,
            )
        if not _has_valid_magic_bytes(data):
            raise UploadValidationError(
                "INVALID_IMAGE_SIGNATURE",
                "Only valid JPEG and PNG image payloads are accepted.",
                415,
            )

        previous_limit = Image.MAX_IMAGE_PIXELS
        Image.MAX_IMAGE_PIXELS = max_pixels
        try:
            with Image.open(io.BytesIO(data)) as img:
                img.verify()
            with Image.open(io.BytesIO(data)) as img2:
                fmt = (img2.format or "").upper()
                if fmt not in ALLOWED_FORMATS:
                    raise UploadValidationError(
                        "UNSUPPORTED_IMAGE_FORMAT",
                        "Image format must be JPEG or PNG.",
                        415,
                    )
                width, height = img2.size
                if width < 32 or height < 32:
                    raise UploadValidationError(
                        "IMAGE_TOO_SMALL",
                        "Image dimensions must be at least 32x32 pixels.",
                        400,
                    )
                if width * height > max_pixels:
                    raise UploadValidationError(
                        "IMAGE_PIXEL_BOMB",
                        "Decoded image pixel count exceeds safety limit.",
                        413,
                    )
                img2.convert("RGB").load()
        except Image.DecompressionBombError as exc:
            raise UploadValidationError(
                "IMAGE_DECOMPRESSION_BOMB",
                "Image exceeds maximum allowed pixel count.",
                413,
            ) from exc
        except UploadValidationError:
            raise
        except (UnidentifiedImageError, OSError, ValueError) as exc:
            raise UploadValidationError(
                "CORRUPTED_IMAGE",
                "Uploaded file could not be decoded as a valid image.",
                400,
            ) from exc
        finally:
            Image.MAX_IMAGE_PIXELS = previous_limit

        mime_type, ext = ALLOWED_FORMATS[fmt]
        digest = hashlib.sha256(data).hexdigest()
        file_uuid = uuid.uuid4()
        storage_key = f"org_{organization_id}/scans/{file_uuid}{ext}"
        target_path = self.resolve_safe_path(storage_key)
        self._atomic_write(target_path, data)

        return StoredImageInfo(
            storage_key=storage_key,
            mime_type=mime_type,
            file_size_bytes=len(data),
            width=width,
            height=height,
            image_sha256=digest,
            sanitized_filename=sanitize_filename(original_filename),
        )

    def store_artifact_bytes(
        self,
        organization_id: uuid.UUID,
        analysis_id: uuid.UUID,
        artifact_name: str,
        data: bytes,
    ) -> tuple[str, str]:
        safe_name = sanitize_filename(artifact_name)
        storage_key = f"org_{organization_id}/artifacts/{analysis_id}/{safe_name}"
        target_path = self.resolve_safe_path(storage_key)
        self._atomic_write(target_path, data)
        sha256 = hashlib.sha256(data).hexdigest()
        return storage_key, sha256

    def read_bytes(self, storage_key: str) -> bytes:
        path = self.resolve_safe_path(storage_key)
        if not path.exists() or not path.is_file():
            raise FileNotFoundError(f"Artifact not found: {storage_key}")
        return path.read_bytes()

    def org_storage_usage_bytes(self, organization_id: uuid.UUID) -> int:
        org_dir = (self.root / f"org_{organization_id}").resolve()
        if not org_dir.is_relative_to(self.root) or not org_dir.exists():
            return 0
        return sum(p.stat().st_size for p in org_dir.rglob("*") if p.is_file())
