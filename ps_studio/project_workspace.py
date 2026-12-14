"""Project Workspace Manager for Phó Tố Sốp AI Studio (Adobe Photoshop 2024).

Enforces 100% project isolation under `D:\\PhoToSop_AI_Studio\\projects\\<YYYY_MM_DD_Slug>\\`:
- project_meta.json
- <Slug>_Main.psd
- inputs/
- assets/cutouts/
- assets/generated/
- exports/
- autosave/  (rolling max 10 PSD copies without altering PS active doc path)
- snapshots/ (PNG + PSD checkpoints with 1-click restore)
- state_history.json
- chat_history.json
"""

from __future__ import annotations

import base64
import io
import json
import re
import shutil
import threading
import unicodedata
from dataclasses import dataclass, field, asdict
from datetime import datetime
from pathlib import Path
from typing import Any, Dict, List, Optional, Tuple

from PIL import Image

from .ps2024_bridge import PS2024Bridge


DEFAULT_WORKSPACE_ROOT = Path(r"D:\PhoToSop_AI_Studio")

CANVAS_PRESETS: Dict[str, Tuple[int, int, float]] = {
    "poster": (1080, 1350, 72.0),
    "banner": (1920, 1080, 72.0),
    "square": (1080, 1080, 72.0),
    "print_a4": (2480, 3508, 300.0),
}


def slugify_project_name(name: str) -> str:
    """Convert Vietnamese/Unicode project name into a clean filesystem-safe slug."""
    text = name.strip().replace("đ", "d").replace("Đ", "D")
    text = unicodedata.normalize("NFKD", text).encode("ascii", "ignore").decode("ascii")
    text = re.sub(r"[^A-Za-z0-9]+", "_", text).strip("_")
    return text or "Untitled_Project"


def _now_iso() -> str:
    return datetime.now().isoformat(timespec="seconds")


def _atomic_write_json(path: Path, data: Any) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    tmp = path.with_suffix(path.suffix + ".tmp")
    tmp.write_text(json.dumps(data, ensure_ascii=False, indent=2), encoding="utf-8")
    tmp.replace(path)


@dataclass
class SnapshotRecord:
    snapshot_id: str
    label: str
    created_at: str
    png_file: str
    psd_file: Optional[str] = None


@dataclass
class ProjectMeta:
    project_id: str
    name: str
    slug: str
    width: int
    height: int
    resolution: float
    psd_file: str
    active_brand: Optional[str] = None
    created_at: str = field(default_factory=_now_iso)
    updated_at: str = field(default_factory=_now_iso)
    summary_notes: List[str] = field(default_factory=list)
    snapshots: List[Dict[str, Any]] = field(default_factory=list)
    schema: str = "ps_studio.project_meta.v1"

    def to_dict(self) -> Dict[str, Any]:
        return asdict(self)

    @classmethod
    def from_dict(cls, data: Dict[str, Any]) -> "ProjectMeta":
        return cls(
            project_id=data["project_id"],
            name=data["name"],
            slug=data["slug"],
            width=int(data.get("width", 1080)),
            height=int(data.get("height", 1080)),
            resolution=float(data.get("resolution", 72.0)),
            psd_file=data["psd_file"],
            active_brand=data.get("active_brand"),
            created_at=data.get("created_at", _now_iso()),
            updated_at=data.get("updated_at", _now_iso()),
            summary_notes=list(data.get("summary_notes", [])),
            snapshots=list(data.get("snapshots", [])),
            schema=data.get("schema", "ps_studio.project_meta.v1"),
        )


class ProjectWorkspace:
    """Manages isolated Photoshop 2024 design projects, Auto-Save, and Snapshots."""

    REQUIRED_SUBDIRS: Tuple[str, ...] = (
        "inputs",
        "assets/cutouts",
        "assets/generated",
        "exports",
        "autosave",
        "snapshots",
        "qc_audit",
    )

    def __init__(self, workspace_root: Path | str = DEFAULT_WORKSPACE_ROOT) -> None:
        self.workspace_root = Path(workspace_root)
        self.projects_root = self.workspace_root / "projects"
        self.projects_root.mkdir(parents=True, exist_ok=True)

    # ------------------------------------------------------------------
    # Directory & Metadata Helpers
    # ------------------------------------------------------------------
    def ensure_project_structure(self, project_dir: Path) -> None:
        project_dir.mkdir(parents=True, exist_ok=True)
        for rel in self.REQUIRED_SUBDIRS:
            (project_dir / rel).mkdir(parents=True, exist_ok=True)
        state_path = project_dir / "state_history.json"
        if not state_path.exists():
            _atomic_write_json(
                state_path,
                {
                    "schema": "ps_studio.state_history.v1",
                    "baseline": None,
                    "events": [],
                },
            )
        chat_path = project_dir / "chat_history.json"
        if not chat_path.exists():
            _atomic_write_json(
                chat_path,
                {
                    "schema": "ps_studio.chat_history.v1",
                    "messages": [],
                },
            )

    def load_meta(self, project_dir: Path | str) -> ProjectMeta:
        pdir = Path(project_dir)
        meta_path = pdir / "project_meta.json"
        if not meta_path.exists():
            raise FileNotFoundError(f"project_meta.json not found in {pdir}")
        data = json.loads(meta_path.read_text(encoding="utf-8"))
        return ProjectMeta.from_dict(data)

    def save_meta(self, project_dir: Path | str, meta: ProjectMeta) -> Path:
        pdir = Path(project_dir)
        meta.updated_at = _now_iso()
        meta_path = pdir / "project_meta.json"
        _atomic_write_json(meta_path, meta.to_dict())
        return meta_path

    def get_psd_path(self, project_dir: Path | str) -> Path:
        pdir = Path(project_dir)
        meta = self.load_meta(pdir)
        return pdir / meta.psd_file

    # ------------------------------------------------------------------
    # Create / Open / List Projects
    # ------------------------------------------------------------------
    def create_project(
        self,
        name: str,
        width: Optional[int] = None,
        height: Optional[int] = None,
        resolution: Optional[float] = None,
        preset: Optional[str] = None,
        bridge: Optional[PS2024Bridge] = None,
        active_brand: Optional[str] = None,
        fill_mode: str = "white",
        init_standard_groups: bool = True,
        date_prefix: Optional[str] = None,
    ) -> Tuple[Path, ProjectMeta]:
        """Create a new isolated project folder and optionally initialize its .PSD in PS 2024."""
        if preset:
            key = preset.strip().lower()
            if key not in CANVAS_PRESETS:
                raise ValueError(f"Unknown preset {preset!r}. Choose from {list(CANVAS_PRESETS)}")
            pw, ph, pres = CANVAS_PRESETS[key]
            width = width or pw
            height = height or ph
            resolution = resolution or pres

        final_w = int(width or 1080)
        final_h = int(height or 1080)
        final_res = float(resolution or 72.0)

        slug = slugify_project_name(name)
        prefix = date_prefix or datetime.now().strftime("%Y_%m_%d")
        base_id = f"{prefix}_{slug}"
        project_dir = self.projects_root / base_id
        counter = 2
        while project_dir.exists():
            project_dir = self.projects_root / f"{base_id}_{counter:02d}"
            counter += 1

        self.ensure_project_structure(project_dir)
        psd_filename = f"{slug}_Main.psd"
        psd_path = project_dir / psd_filename

        meta = ProjectMeta(
            project_id=project_dir.name,
            name=name.strip(),
            slug=slug,
            width=final_w,
            height=final_h,
            resolution=final_res,
            psd_file=psd_filename,
            active_brand=active_brand,
        )
        self.save_meta(project_dir, meta)

        if bridge is not None:
            bridge.create_document(
                name=slug,
                width=final_w,
                height=final_h,
                resolution=final_res,
                fill_mode=fill_mode,
            )
            if init_standard_groups:
                bridge.ensure_standard_groups()
            bridge.save_as_psd(psd_path, as_copy=False)
            self.create_snapshot(project_dir, bridge, label="goc", save_psd=True)
            meta = self.load_meta(project_dir)

        return project_dir, meta

    def open_project(
        self, project_dir: Path | str, bridge: Optional[PS2024Bridge] = None
    ) -> Tuple[Path, ProjectMeta]:
        pdir = Path(project_dir)
        self.ensure_project_structure(pdir)
        meta = self.load_meta(pdir)
        psd_path = pdir / meta.psd_file
        if bridge is not None:
            if not psd_path.exists():
                raise FileNotFoundError(f"Main PSD file not found: {psd_path}")
            bridge.open_document(psd_path)
        return pdir, meta

    def delete_project(
        self, project_dir: Path | str, bridge: Optional[PS2024Bridge] = None
    ) -> Dict[str, Any]:
        """Safely close active project doc (if open) and delete the project folder under projects/."""
        pdir = Path(project_dir).resolve()
        root = self.projects_root.resolve()
        if root not in pdir.parents:
            raise ValueError(f"Refusing to delete path outside projects root: {pdir}")
        if not pdir.exists():
            return {"deleted": False, "project_id": pdir.name, "reason": "not_found"}

        closed_doc = False
        if bridge is not None:
            try:
                info = bridge.get_app_info()
                act_path = info.get("active_path") or ""
                if act_path and pdir in Path(act_path).resolve().parents:
                    bridge.close_document(save_changes=False)
                    closed_doc = True
                else:
                    meta_file = pdir / "project_meta.json"
                    if meta_file.exists():
                        m = self.load_meta(pdir)
                        if info.get("active_document") == m.psd_file:
                            bridge.close_document(save_changes=False)
                            closed_doc = True
            except Exception:
                pass

        shutil.rmtree(pdir, ignore_errors=False)
        return {"deleted": True, "project_id": pdir.name, "closed_doc": closed_doc}

    def find_project_for_document_path(self, doc_path: str | Path) -> Optional[Path]:
        """Return matching `projects/<id>/` directory if an open PS document belongs to one."""
        if not doc_path:
            return None
        try:
            resolved = Path(doc_path).resolve()
            root = self.projects_root.resolve()
            if root in resolved.parents:
                for parent in resolved.parents:
                    if parent.parent == root and (parent / "project_meta.json").exists():
                        return parent
        except Exception:
            pass
        return None

    def save_pasted_image(
        self,
        base64_data: str,
        mime_type: str = "image/png",
        project_dir: Optional[Path | str] = None,
        staging_dir: Optional[Path | str] = None,
    ) -> Path:
        """Decode clipboard Ctrl+V base64 image and save as PNG in inputs/ (or staging dir)."""
        raw_b64 = base64_data.split(",", 1)[1] if "," in base64_data else base64_data
        raw_bytes = base64.b64decode(raw_b64)
        img = Image.open(io.BytesIO(raw_bytes))
        if img.mode not in ("RGB", "RGBA"):
            img = img.convert("RGBA" if "A" in img.getbands() else "RGB")

        if project_dir is not None:
            target_dir = Path(project_dir) / "inputs"
        elif staging_dir is not None:
            target_dir = Path(staging_dir)
        else:
            target_dir = self.projects_root / "_staging_inputs"
        target_dir.mkdir(parents=True, exist_ok=True)

        stamp = datetime.now().strftime("%Y%m%d_%H%M%S")
        dest = target_dir / f"paste_{stamp}.png"
        idx = 1
        while dest.exists():
            dest = target_dir / f"paste_{stamp}_{idx:02d}.png"
            idx += 1
        img.save(dest, "PNG")
        return dest

    def list_projects(self) -> List[Dict[str, Any]]:
        results: List[Dict[str, Any]] = []
        if not self.projects_root.exists():
            return results
        for child in sorted(self.projects_root.iterdir(), reverse=True):
            if not child.is_dir():
                continue
            meta_file = child / "project_meta.json"
            if not meta_file.exists():
                continue
            try:
                data = json.loads(meta_file.read_text(encoding="utf-8"))
                results.append(
                    {
                        "project_dir": str(child),
                        "project_id": data.get("project_id", child.name),
                        "name": data.get("name", child.name),
                        "width": data.get("width"),
                        "height": data.get("height"),
                        "active_brand": data.get("active_brand"),
                        "psd_exists": bool(
                            data.get("psd_file") and (child / data["psd_file"]).exists()
                        ),
                        "updated_at": data.get("updated_at", ""),
                    }
                )
            except Exception:
                continue
        return results

    # ------------------------------------------------------------------
    # Auto-Save (Rolling Max 10 Copies) & Snapshots
    # ------------------------------------------------------------------
    def save_autosave(
        self,
        project_dir: Path | str,
        bridge: PS2024Bridge,
        max_keep: int = 10,
    ) -> Path:
        """Save a rolling PSD backup in `autosave/` without hijacking PS active file path."""
        pdir = Path(project_dir)
        autosave_dir = pdir / "autosave"
        autosave_dir.mkdir(parents=True, exist_ok=True)

        stamp = datetime.now().strftime("%Y%m%d_%H%M%S")
        target = autosave_dir / f"auto_{stamp}.psd"
        idx = 1
        while target.exists():
            target = autosave_dir / f"auto_{stamp}_{idx:02d}.psd"
            idx += 1

        bridge.save_copy_psd(target)

        # Rotate old autosaves, keeping newest `max_keep`
        existing = sorted(
            autosave_dir.glob("auto_*.psd"),
            key=lambda p: p.stat().st_mtime,
            reverse=True,
        )
        for stale in existing[max_keep:]:
            try:
                stale.unlink()
            except OSError:
                pass

        return target

    def create_snapshot(
        self,
        project_dir: Path | str,
        bridge: PS2024Bridge,
        label: str,
        save_psd: bool = True,
    ) -> SnapshotRecord:
        """Capture a numbered snapshot (`v00`, `v01`, ...) in `snapshots/`."""
        pdir = Path(project_dir)
        snap_dir = pdir / "snapshots"
        snap_dir.mkdir(parents=True, exist_ok=True)
        meta = self.load_meta(pdir)

        next_idx = len(meta.snapshots)
        tag = f"v{next_idx:02d}"
        safe_label = slugify_project_name(label).lower()
        stem = f"{tag}_{safe_label}"

        png_name = f"{stem}.png"
        png_path = snap_dir / png_name
        bridge.export_png(png_path)

        psd_name: Optional[str] = None
        if save_psd:
            psd_name = f"{stem}.psd"
            bridge.save_copy_psd(snap_dir / psd_name)

        record = SnapshotRecord(
            snapshot_id=tag,
            label=label,
            created_at=_now_iso(),
            png_file=f"snapshots/{png_name}",
            psd_file=f"snapshots/{psd_name}" if psd_name else None,
        )
        meta.snapshots.append(asdict(record))
        self.save_meta(pdir, meta)
        return record

    def restore_snapshot(
        self,
        project_dir: Path | str,
        bridge: PS2024Bridge,
        snapshot_id: str,
    ) -> Path:
        """Restore a saved snapshot `.psd` back as the main PSD and reopen it in PS 2024."""
        pdir = Path(project_dir)
        meta = self.load_meta(pdir)
        target_rec = None
        for rec in meta.snapshots:
            if rec.get("snapshot_id") == snapshot_id:
                target_rec = rec
                break
        if not target_rec:
            raise ValueError(f"Snapshot {snapshot_id!r} not found in {pdir.name}")
        if not target_rec.get("psd_file"):
            raise ValueError(f"Snapshot {snapshot_id!r} does not contain a PSD backup.")

        snap_psd = pdir / target_rec["psd_file"]
        if not snap_psd.exists():
            raise FileNotFoundError(f"Snapshot PSD missing: {snap_psd}")

        # Safety backup before overwriting main PSD
        try:
            self.save_autosave(pdir, bridge)
        except Exception:
            pass

        main_psd = pdir / meta.psd_file
        bridge.close_document(save_changes=False)
        shutil.copy2(snap_psd, main_psd)
        bridge.open_document(main_psd)
        return main_psd

    # ------------------------------------------------------------------
    # Inputs, Exports & Isolated Chat History
    # ------------------------------------------------------------------
    def ingest_input_file(self, project_dir: Path | str, source_path: Path | str) -> Path:
        pdir = Path(project_dir)
        inputs_dir = pdir / "inputs"
        inputs_dir.mkdir(parents=True, exist_ok=True)
        src = Path(source_path)
        if not src.exists():
            raise FileNotFoundError(f"Input file not found: {src}")
        existing_count = len([p for p in inputs_dir.iterdir() if p.is_file()])
        safe_stem = slugify_project_name(src.stem).lower()
        dest = inputs_dir / f"{existing_count + 1:02d}_{safe_stem}{src.suffix.lower()}"
        shutil.copy2(src, dest)
        return dest

    def export_final(
        self,
        project_dir: Path | str,
        bridge: PS2024Bridge,
        filename: Optional[str] = None,
        fmt: str = "png",
        quality: int = 10,
    ) -> Path:
        pdir = Path(project_dir)
        exports_dir = pdir / "exports"
        exports_dir.mkdir(parents=True, exist_ok=True)
        meta = self.load_meta(pdir)
        ext = fmt.strip().lower().lstrip(".")
        if not filename:
            stamp = datetime.now().strftime("%Y%m%d_%H%M")
            filename = f"{meta.slug}_Final_{stamp}.{ext}"
        target = exports_dir / filename
        if ext in ("jpg", "jpeg"):
            bridge.export_jpg(target, quality=quality)
        else:
            bridge.export_png(target)
        return target

    def append_chat_message(
        self,
        project_dir: Path | str,
        role: str,
        content: str,
        attachments: Optional[List[str]] = None,
        extra: Optional[Dict[str, Any]] = None,
    ) -> Dict[str, Any]:
        pdir = Path(project_dir)
        chat_path = pdir / "chat_history.json"
        if chat_path.exists():
            data = json.loads(chat_path.read_text(encoding="utf-8"))
        else:
            data = {"schema": "ps_studio.chat_history.v1", "messages": []}
        entry = {
            "timestamp": _now_iso(),
            "role": role,
            "content": content,
            "attachments": attachments or [],
            "extra": extra or {},
        }
        data["messages"].append(entry)
        _atomic_write_json(chat_path, data)
        return entry

    def load_chat_history(self, project_dir: Path | str, limit: int = 20) -> List[Dict[str, Any]]:
        chat_path = Path(project_dir) / "chat_history.json"
        if not chat_path.exists():
            return []
        data = json.loads(chat_path.read_text(encoding="utf-8"))
        msgs = data.get("messages", [])
        return msgs[-limit:] if limit > 0 else msgs


class PeriodicAutoSaver:
    """Optional background timer that triggers rolling Auto-Save at a fixed interval."""

    def __init__(
        self,
        workspace: ProjectWorkspace,
        project_dir: Path | str,
        bridge: PS2024Bridge,
        interval_sec: float = 300.0,
        max_keep: int = 10,
    ) -> None:
        self.workspace = workspace
        self.project_dir = Path(project_dir)
        self.bridge = bridge
        self.interval_sec = interval_sec
        self.max_keep = max_keep
        self._stop_event = threading.Event()
        self._thread: Optional[threading.Thread] = None

    def start(self) -> None:
        if self._thread and self._thread.is_alive():
            return
        self._stop_event.clear()
        self._thread = threading.Thread(target=self._run, daemon=True, name="PSAutoSaver")
        self._thread.start()

    def stop(self) -> None:
        self._stop_event.set()
        if self._thread:
            self._thread.join(timeout=2.0)

    def _run(self) -> None:
        while not self._stop_event.wait(self.interval_sec):
            try:
                self.workspace.save_autosave(self.project_dir, self.bridge, max_keep=self.max_keep)
            except Exception:
                pass
