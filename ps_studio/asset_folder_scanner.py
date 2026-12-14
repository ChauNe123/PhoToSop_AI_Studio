"""READ-ONLY Windows Reference & Asset Folder Scanner (V5.0 Step 1).

100% general-purpose across ALL design projects (zero hardcoded brand/project/layer names):
- Automatically extracts valid Windows directory paths mentioned in a user prompt
  (quoted or unquoted, backslashes or forward slashes, with or without spaces).
- Recursively scans up to `max_depth=3` levels for supported asset files
  (`.png`, `.jpg`, `.jpeg`, `.webp`, `.svg`, `.psd`, `.txt`), reading pixel dimensions
  (`W×H`) for images and a compact text snippet for `.txt` brief/copy files.
- STRICTLY READ-ONLY: NEVER creates, modifies, renames, or deletes any file in
  external reference folders.
"""

from __future__ import annotations

import os
import re
from pathlib import Path
from typing import Any, Dict, List, Optional, Sequence, Tuple

from PIL import Image


SUPPORTED_IMAGE_EXTS = {".png", ".jpg", ".jpeg", ".webp", ".psd"}
SUPPORTED_VECTOR_EXTS = {".svg"}
SUPPORTED_TEXT_EXTS = {".txt"}
SUPPORTED_ASSET_EXTS = SUPPORTED_IMAGE_EXTS | SUPPORTED_VECTOR_EXTS | SUPPORTED_TEXT_EXTS

SKIP_DIR_NAMES = {
    ".git",
    ".svn",
    "__pycache__",
    "node_modules",
    ".venv",
    ".venv_onnx",
    "$recycle.bin",
    "system volume information",
}

# Matches quoted Windows paths ("D:\..." or 'D:\...') OR unquoted paths starting with Drive:\ or Drive:/
_QUOTED_WIN_PATH_RE = re.compile(r'["\']([A-Za-z]:[\\/][^"\'\r\n]+)["\']')
_UNQUOTED_WIN_PATH_RE = re.compile(r'(?<![A-Za-z0-9_])([A-Za-z]:[\\/][^\r\n"\'<>|*?]+)')
_TRAILING_PUNCT = ".,;:!?)]}>'\"` \t"


def _resolve_longest_existing_dir(raw_candidate: str) -> Optional[Path]:
    """Resolve an unquoted candidate string (which may contain trailing prose) to the longest existing directory."""
    cleaned = raw_candidate.strip().rstrip(_TRAILING_PUNCT)
    if not cleaned:
        return None

    # 1. Direct check first (fast path for quoted or clean paths)
    try:
        p = Path(cleaned)
        if p.exists():
            if p.is_dir():
                return p.resolve()
            if p.is_file() and p.parent.is_dir():
                return p.parent.resolve()
    except OSError:
        pass

    # 2. Progressively trim trailing words/clauses separated by punctuation or spaces
    #    so unquoted paths with spaces inside prose (e.g. `D:\Kho Logo 2026 để ghép banner`) resolve cleanly!
    parts = re.split(r"([,;()\t]+|\s+)", cleaned)
    for end_idx in range(len(parts), 0, -1):
        cand = "".join(parts[:end_idx]).strip().rstrip(_TRAILING_PUNCT)
        if len(cand) < 3 or cand[1] != ":":
            break
        try:
            p = Path(cand)
            if p.exists():
                if p.is_dir():
                    return p.resolve()
                if p.is_file() and p.parent.is_dir():
                    return p.parent.resolve()
        except OSError:
            continue
    return None


class AssetFolderScanner:
    """READ-ONLY scanner discovering Windows asset directories from prompts and indexing files."""

    def __init__(
        self,
        max_depth: int = 3,
        max_files_per_folder: int = 120,
        max_txt_preview_chars: int = 320,
    ) -> None:
        self.max_depth = max(0, int(max_depth))
        self.max_files_per_folder = max(1, int(max_files_per_folder))
        self.max_txt_preview_chars = max(40, int(max_txt_preview_chars))

    def extract_folder_paths(self, prompt: str) -> List[Path]:
        """Extract unique, existing Windows directory paths mentioned anywhere in `prompt`."""
        text = str(prompt or "")
        if not text:
            return []

        found: List[Path] = []
        seen: set[str] = set()

        def _add_candidate(raw: str) -> None:
            resolved = _resolve_longest_existing_dir(raw)
            if resolved is None:
                return
            key = str(resolved).lower()
            if key not in seen:
                seen.add(key)
                found.append(resolved)

        # Quoted paths first (exact boundaries even with spaces)
        for m in _QUOTED_WIN_PATH_RE.finditer(text):
            _add_candidate(m.group(1))

        # Unquoted drive paths
        for m in _UNQUOTED_WIN_PATH_RE.finditer(text):
            _add_candidate(m.group(1))

        return found

    def _inspect_file_readonly(self, root: Path, file_path: Path) -> Optional[Dict[str, Any]]:
        """Read metadata of a single asset file strictly READ-ONLY."""
        ext = file_path.suffix.lower()
        if ext not in SUPPORTED_ASSET_EXTS:
            return None

        try:
            stat = file_path.stat()
            size_kb = round(stat.st_size / 1024.0, 1)
        except OSError:
            return None

        rel_str = file_path.relative_to(root).as_posix()
        abs_str = file_path.resolve().as_posix()

        entry: Dict[str, Any] = {
            "name": file_path.name,
            "rel_path": rel_str,
            "abs_path": abs_str,
            "ext": ext,
            "size_kb": size_kb,
        }

        if ext in SUPPORTED_IMAGE_EXTS:
            entry["kind"] = "psd" if ext == ".psd" else "image"
            try:
                with Image.open(file_path) as im:
                    w, h = im.size
                    entry["width"] = int(w)
                    entry["height"] = int(h)
                    entry["mode"] = str(im.mode)
                    if im.mode in ("RGBA", "LA") or "transparency" in im.info:
                        entry["has_alpha"] = True
            except Exception:
                entry["width"] = None
                entry["height"] = None
        elif ext in SUPPORTED_VECTOR_EXTS:
            entry["kind"] = "vector"
        elif ext in SUPPORTED_TEXT_EXTS:
            entry["kind"] = "text"
            try:
                raw_txt = file_path.read_text(encoding="utf-8", errors="replace").strip()
                if len(raw_txt) > self.max_txt_preview_chars:
                    raw_txt = raw_txt[: self.max_txt_preview_chars] + "..."
                entry["preview"] = raw_txt
            except Exception:
                entry["preview"] = ""

        return entry

    def scan_folder(self, folder: Path | str, max_depth: Optional[int] = None) -> Dict[str, Any]:
        """Recursively scan `folder` (up to `max_depth` levels) strictly READ-ONLY."""
        root = Path(folder).resolve()
        if not root.exists() or not root.is_dir():
            return {
                "root": root.as_posix(),
                "exists": False,
                "read_only": True,
                "file_count": 0,
                "truncated": False,
                "files": [],
            }

        depth_limit = self.max_depth if max_depth is None else max(0, int(max_depth))
        files: List[Dict[str, Any]] = []
        truncated = False

        for dirpath, dirnames, filenames in os.walk(root):
            cur_dir = Path(dirpath)
            rel_parts = () if cur_dir == root else cur_dir.relative_to(root).parts
            cur_depth = len(rel_parts)

            # Prune hidden/system dirs and enforce max_depth (e.g. depth 0, 1, 2, 3)
            if cur_depth >= depth_limit:
                dirnames[:] = []
            else:
                dirnames[:] = sorted(
                    d for d in dirnames if not d.startswith(".") and d.lower() not in SKIP_DIR_NAMES
                )

            for fname in sorted(filenames):
                if len(files) >= self.max_files_per_folder:
                    truncated = True
                    break
                fpath = cur_dir / fname
                meta = self._inspect_file_readonly(root, fpath)
                if meta is not None:
                    files.append(meta)
            if truncated:
                break

        return {
            "root": root.as_posix(),
            "exists": True,
            "read_only": True,
            "max_depth": depth_limit,
            "file_count": len(files),
            "truncated": truncated,
            "files": files,
        }

    def scan_prompt(self, prompt: str, extra_folders: Optional[Sequence[Path | str]] = None) -> Dict[str, Any]:
        """Auto-detect folders in `prompt` (plus any explicit `extra_folders`) and return a compact catalog."""
        folders: List[Path] = self.extract_folder_paths(prompt)
        seen = {str(p).lower() for p in folders}
        for ef in extra_folders or []:
            p = Path(ef)
            if p.exists() and p.is_dir():
                rp = p.resolve()
                key = str(rp).lower()
                if key not in seen:
                    seen.add(key)
                    folders.append(rp)

        scanned = [self.scan_folder(f) for f in folders]
        total = sum(int(s.get("file_count", 0)) for s in scanned)
        return {
            "folders": scanned,
            "folder_count": len(scanned),
            "total_files": total,
        }

    @staticmethod
    def format_prompt_context(scan_result: Optional[Dict[str, Any]], max_items_per_folder: int = 40) -> str:
        """Render a compact JSON-oriented context block for `ContextDietPacket`."""
        if not scan_result or not scan_result.get("folders"):
            return ""

        lines: List[str] = [
            "READ-ONLY INPUT REPOSITORY (TUYỆT ĐỐI KHÔNG ghi/sửa/xuất file vào các thư mục ngoài này; mọi thành phẩm PHẢI xuất vào thư mục Project hiện tại trong D:/PhoToSop_AI_Studio/projects/)."
        ]
        for folder in scan_result["folders"]:
            root = folder.get("root", "")
            files = folder.get("files") or []
            lines.append(f"Folder: {root} ({len(files)} files, read_only=true)")
            for item in files[:max_items_per_folder]:
                if item.get("kind") in ("image", "psd"):
                    dims = f"{item.get('width')}x{item.get('height')}" if item.get("width") else "unknown"
                    alpha = ", alpha" if item.get("has_alpha") else ""
                    lines.append(f"  - [{item['kind']}] {item['rel_path']} ({dims}{alpha}) -> {item['abs_path']}")
                elif item.get("kind") == "text":
                    prev = str(item.get("preview") or "").replace("\n", " ")[:180]
                    lines.append(f"  - [txt] {item['rel_path']}: \"{prev}\" -> {item['abs_path']}")
                else:
                    lines.append(f"  - [{item.get('kind', 'file')}] {item['rel_path']} -> {item['abs_path']}")
            if len(files) > max_items_per_folder:
                lines.append(f"  ... (+{len(files) - max_items_per_folder} more files)")
        return "\n".join(lines)
