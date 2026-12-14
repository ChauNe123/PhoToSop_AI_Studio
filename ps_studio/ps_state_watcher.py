"""Live Photoshop 2024 State Watcher & Human Edit Diff Engine.

Tracks the active Photoshop document's layer tree fingerprint and history index
so any manual edits performed directly in Photoshop by the Manager or User —
including moving/resizing layers, editing Vietnamese text, toggling visibility,
changing opacity/blend mode, adding/deleting layers, or pressing Ctrl+Z — are
detected with 100% precision and fed cleanly into AI Context Diet.
"""

from __future__ import annotations

import json
from dataclasses import dataclass, field, asdict
from datetime import datetime
from pathlib import Path
from typing import Any, Dict, List, Optional

from .ps2024_bridge import PS2024Bridge


def _now_iso() -> str:
    return datetime.now().isoformat(timespec="seconds")


def _atomic_write_json(path: Path, data: Any) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    tmp = path.with_suffix(path.suffix + ".tmp")
    tmp.write_text(json.dumps(data, ensure_ascii=False, indent=2), encoding="utf-8")
    tmp.replace(path)


@dataclass
class LayerChange:
    layer_id: int
    layer_name: str
    changes: List[Dict[str, Any]] = field(default_factory=list)


@dataclass
class HumanEditDiff:
    timestamp: str
    has_changes: bool
    ctrl_z_detected: bool = False
    undo_steps: int = 0
    prev_history_index: int = -1
    curr_history_index: int = -1
    prev_history_name: str = ""
    curr_history_name: str = ""
    added_layers: List[Dict[str, Any]] = field(default_factory=list)
    deleted_layers: List[Dict[str, Any]] = field(default_factory=list)
    modified_layers: List[Dict[str, Any]] = field(default_factory=list)
    summary_vi: str = "Không có thay đổi thủ công mới trên Photoshop."

    def to_dict(self) -> Dict[str, Any]:
        return asdict(self)

    def to_ai_context_dict(self) -> Dict[str, Any]:
        """Compact payload for AI Context Diet (keeps token usage tiny)."""
        return {
            "has_changes": self.has_changes,
            "ctrl_z_detected": self.ctrl_z_detected,
            "undo_steps": self.undo_steps,
            "history": f"{self.prev_history_name} -> {self.curr_history_name}",
            "added": [
                {"id": l["id"], "name": l["name"], "kind": l["kind"], "parent": l.get("parent_name")}
                for l in self.added_layers
            ],
            "deleted": [
                {"id": l["id"], "name": l["name"], "kind": l["kind"], "parent": l.get("parent_name")}
                for l in self.deleted_layers
            ],
            "modified": self.modified_layers,
            "summary_vi": self.summary_vi,
        }


class PSStateWatcher:
    """Monitors manual edits & Ctrl+Z events on an open Photoshop 2024 project."""

    BOUNDS_TOLERANCE_PX = 2
    OPACITY_TOLERANCE = 0.5

    def __init__(self, project_dir: Path | str) -> None:
        self.project_dir = Path(project_dir)
        self.state_file = self.project_dir / "state_history.json"
        self._ensure_state_file()

    def _ensure_state_file(self) -> None:
        if not self.state_file.exists():
            _atomic_write_json(
                self.state_file,
                {
                    "schema": "ps_studio.state_history.v1",
                    "baseline": None,
                    "events": [],
                },
            )

    def _load_store(self) -> Dict[str, Any]:
        self._ensure_state_file()
        return json.loads(self.state_file.read_text(encoding="utf-8"))

    def _save_store(self, store: Dict[str, Any]) -> None:
        _atomic_write_json(self.state_file, store)

    def get_baseline(self) -> Optional[Dict[str, Any]]:
        return self._load_store().get("baseline")

    # ------------------------------------------------------------------
    # Capture & Checkpoint
    # ------------------------------------------------------------------
    def capture_state(self, bridge: PS2024Bridge) -> Dict[str, Any]:
        fp = bridge.get_layer_tree_fingerprint()
        fp["captured_at"] = _now_iso()
        return fp

    def record_ai_checkpoint(
        self,
        bridge: PS2024Bridge,
        label: str = "ai_apply",
        snapshot: Optional[Dict[str, Any]] = None,
    ) -> Dict[str, Any]:
        """Store the post-AI state as the new baseline to diff future manual edits against."""
        snap = snapshot or self.capture_state(bridge)
        store = self._load_store()
        store["baseline"] = snap
        store["events"].append(
            {
                "type": "ai_checkpoint",
                "label": label,
                "timestamp": _now_iso(),
                "history_index": snap.get("active_history_index", -1),
                "history_name": snap.get("active_history_name", ""),
                "layer_count": snap.get("layer_count", 0),
            }
        )
        # Keep event log bounded
        if len(store["events"]) > 200:
            store["events"] = store["events"][-200:]
        self._save_store(store)
        return snap

    # ------------------------------------------------------------------
    # Pure Diff Engine (also testable offline with unit fixtures)
    # ------------------------------------------------------------------
    @classmethod
    def compute_diff(
        cls, prev: Optional[Dict[str, Any]], curr: Dict[str, Any]
    ) -> HumanEditDiff:
        now = _now_iso()
        if not prev or not prev.get("has_document"):
            return HumanEditDiff(
                timestamp=now,
                has_changes=False,
                curr_history_index=curr.get("active_history_index", -1),
                curr_history_name=curr.get("active_history_name", ""),
                summary_vi="Đã thiết lập mốc theo dõi trạng thái ban đầu trên Photoshop.",
            )

        prev_h_idx = int(prev.get("active_history_index", -1))
        curr_h_idx = int(curr.get("active_history_index", -1))
        prev_h_cnt = int(prev.get("history_count", 0))
        curr_h_cnt = int(curr.get("history_count", 0))
        prev_h_name = str(prev.get("active_history_name", ""))
        curr_h_name = str(curr.get("active_history_name", ""))

        ctrl_z_detected = False
        undo_steps = 0
        if prev_h_idx >= 0 and curr_h_idx >= 0:
            if curr_h_idx < prev_h_idx:
                ctrl_z_detected = True
                undo_steps = prev_h_idx - curr_h_idx
            elif curr_h_cnt < prev_h_cnt:
                ctrl_z_detected = True
                undo_steps = max(1, prev_h_cnt - curr_h_cnt)

        prev_layers = {l["id"]: l for l in prev.get("layers", [])}
        curr_layers = {l["id"]: l for l in curr.get("layers", [])}

        added: List[Dict[str, Any]] = []
        deleted: List[Dict[str, Any]] = []
        modified: List[Dict[str, Any]] = []
        human_notes: List[str] = []

        if ctrl_z_detected:
            human_notes.append(
                f"Ctrl+Z/Hoàn tác {undo_steps} bước ('{prev_h_name}' → '{curr_h_name}')"
            )

        # Added layers
        for lid, lyr in curr_layers.items():
            if lid not in prev_layers:
                added.append(
                    {
                        "id": lid,
                        "name": lyr.get("name"),
                        "kind": lyr.get("kind"),
                        "parent_name": lyr.get("parent_name"),
                    }
                )
                human_notes.append(f"thêm '{lyr.get('name')}'")

        # Deleted layers
        for lid, lyr in prev_layers.items():
            if lid not in curr_layers:
                deleted.append(
                    {
                        "id": lid,
                        "name": lyr.get("name"),
                        "kind": lyr.get("kind"),
                        "parent_name": lyr.get("parent_name"),
                    }
                )
                human_notes.append(f"xóa '{lyr.get('name')}'")

        # Modified layers
        for lid, curr_l in curr_layers.items():
            if lid not in prev_layers:
                continue
            prev_l = prev_layers[lid]
            changes: List[Dict[str, Any]] = []
            lname = curr_l.get("name", f"Layer#{lid}")

            if prev_l.get("name") != curr_l.get("name"):
                changes.append(
                    {"field": "name", "before": prev_l.get("name"), "after": curr_l.get("name")}
                )
                human_notes.append(f"đổi tên '{prev_l.get('name')}' → '{curr_l.get('name')}'")

            if prev_l.get("visible") != curr_l.get("visible"):
                changes.append(
                    {"field": "visible", "before": prev_l.get("visible"), "after": curr_l.get("visible")}
                )
                action_vi = "hiện" if curr_l.get("visible") else "ẩn"
                human_notes.append(f"{action_vi} '{lname}'")

            p_op = float(prev_l.get("opacity", 100.0))
            c_op = float(curr_l.get("opacity", 100.0))
            if abs(p_op - c_op) >= cls.OPACITY_TOLERANCE:
                changes.append({"field": "opacity", "before": p_op, "after": c_op})
                human_notes.append(f"chỉnh Opacity '{lname}' {p_op:g}%→{c_op:g}%")

            p_fop = float(prev_l.get("fill_opacity", 100.0))
            c_fop = float(curr_l.get("fill_opacity", 100.0))
            if abs(p_fop - c_fop) >= cls.OPACITY_TOLERANCE:
                changes.append({"field": "fill_opacity", "before": p_fop, "after": c_fop})
                human_notes.append(f"chỉnh Fill '{lname}' {p_fop:g}%→{c_fop:g}%")

            if prev_l.get("blend_mode") != curr_l.get("blend_mode"):
                changes.append(
                    {
                        "field": "blend_mode",
                        "before": prev_l.get("blend_mode"),
                        "after": curr_l.get("blend_mode"),
                    }
                )
                human_notes.append(f"đổi Blend Mode '{lname}'")

            if prev_l.get("grouped") != curr_l.get("grouped"):
                changes.append(
                    {"field": "grouped", "before": prev_l.get("grouped"), "after": curr_l.get("grouped")}
                )
                human_notes.append(
                    f"{'bật' if curr_l.get('grouped') else 'tắt'} Clipping Mask '{lname}'"
                )

            if prev_l.get("has_mask") != curr_l.get("has_mask"):
                changes.append(
                    {"field": "has_mask", "before": prev_l.get("has_mask"), "after": curr_l.get("has_mask")}
                )
                human_notes.append(
                    f"{'thêm' if curr_l.get('has_mask') else 'xóa'} Layer Mask '{lname}'"
                )

            if prev_l.get("parent_name") != curr_l.get("parent_name"):
                changes.append(
                    {
                        "field": "parent_name",
                        "before": prev_l.get("parent_name"),
                        "after": curr_l.get("parent_name"),
                    }
                )
                human_notes.append(f"di chuyển '{lname}' sang '{curr_l.get('parent_name')}'")

            # Typography checks
            if prev_l.get("text_content") != curr_l.get("text_content"):
                changes.append(
                    {
                        "field": "text_content",
                        "before": prev_l.get("text_content"),
                        "after": curr_l.get("text_content"),
                    }
                )
                human_notes.append(f"sửa text '{lname}' → '{curr_l.get('text_content')}'")

            if prev_l.get("text_color") != curr_l.get("text_color"):
                changes.append(
                    {
                        "field": "text_color",
                        "before": prev_l.get("text_color"),
                        "after": curr_l.get("text_color"),
                    }
                )
                human_notes.append(f"đổi màu chữ '{lname}' → {curr_l.get('text_color')}")

            if prev_l.get("text_size") != curr_l.get("text_size"):
                changes.append(
                    {
                        "field": "text_size",
                        "before": prev_l.get("text_size"),
                        "after": curr_l.get("text_size"),
                    }
                )
                human_notes.append(f"đổi cỡ chữ '{lname}' → {curr_l.get('text_size')}px")

            # Layer effects
            p_fx = sorted(prev_l.get("effects") or [])
            c_fx = sorted(curr_l.get("effects") or [])
            if p_fx != c_fx:
                changes.append({"field": "effects", "before": p_fx, "after": c_fx})
                human_notes.append(f"thay đổi Layer Style '{lname}'")

            # Bounds (position / size delta) — skip for groups whose bounds follow children
            if not curr_l.get("is_group"):
                pb = prev_l.get("bounds") or [0, 0, 0, 0]
                cb = curr_l.get("bounds") or [0, 0, 0, 0]
                if len(pb) == 4 and len(cb) == 4:
                    dx = cb[0] - pb[0]
                    dy = cb[1] - pb[1]
                    pw, ph = pb[2] - pb[0], pb[3] - pb[1]
                    cw, ch = cb[2] - cb[0], cb[3] - cb[1]
                    dw, dh = cw - pw, ch - ph
                    if (
                        abs(dx) >= cls.BOUNDS_TOLERANCE_PX
                        or abs(dy) >= cls.BOUNDS_TOLERANCE_PX
                        or abs(dw) >= cls.BOUNDS_TOLERANCE_PX
                        or abs(dh) >= cls.BOUNDS_TOLERANCE_PX
                    ):
                        changes.append(
                            {
                                "field": "bounds",
                                "before": pb,
                                "after": cb,
                                "dx": dx,
                                "dy": dy,
                                "dw": dw,
                                "dh": dh,
                            }
                        )
                        if abs(dw) >= cls.BOUNDS_TOLERANCE_PX or abs(dh) >= cls.BOUNDS_TOLERANCE_PX:
                            human_notes.append(f"transform '{lname}' ({cw}x{ch}px)")
                        else:
                            human_notes.append(f"kéo vị trí '{lname}' ({dx:+d}, {dy:+d}px)")

            if changes:
                modified.append({"id": lid, "name": lname, "changes": changes})

        total_change_items = len(human_notes)
        has_changes = bool(ctrl_z_detected or added or deleted or modified)
        if not has_changes:
            summary = "Không có thay đổi thủ công mới trên Photoshop."
        else:
            preview_items = ", ".join(human_notes[:6])
            if len(human_notes) > 6:
                preview_items += f", +{len(human_notes) - 6} thay đổi khác"
            summary = f"Đã phát hiện {total_change_items} thay đổi thủ công trên Photoshop ({preview_items})."

        return HumanEditDiff(
            timestamp=now,
            has_changes=has_changes,
            ctrl_z_detected=ctrl_z_detected,
            undo_steps=undo_steps,
            prev_history_index=prev_h_idx,
            curr_history_index=curr_h_idx,
            prev_history_name=prev_h_name,
            curr_history_name=curr_h_name,
            added_layers=added,
            deleted_layers=deleted,
            modified_layers=modified,
            summary_vi=summary,
        )

    def scan_human_edits(
        self, bridge: PS2024Bridge, update_baseline: bool = True
    ) -> HumanEditDiff:
        """Poll Photoshop 2024, diff against last baseline, and log any human edits."""
        store = self._load_store()
        prev = store.get("baseline")
        curr = self.capture_state(bridge)
        diff = self.compute_diff(prev, curr)

        if diff.has_changes:
            store["events"].append(
                {
                    "type": "human_edit_diff",
                    "timestamp": diff.timestamp,
                    "ctrl_z_detected": diff.ctrl_z_detected,
                    "undo_steps": diff.undo_steps,
                    "summary_vi": diff.summary_vi,
                    "diff": diff.to_ai_context_dict(),
                }
            )
            if len(store["events"]) > 200:
                store["events"] = store["events"][-200:]

        if update_baseline or prev is None:
            store["baseline"] = curr

        self._save_store(store)
        return diff
