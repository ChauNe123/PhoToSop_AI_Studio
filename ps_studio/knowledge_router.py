"""Context-Diet Knowledge Router for Phó Tố Sốp AI Studio.

Silently selects ONLY the 2–3 most relevant skill excerpts from:
- `knowledge/ps2024/` (5 specialized Photoshop 2024 operational files)
- `knowledge/skills/` (READ-ONLY 5 core PTS skill guides)
- `knowledge/knowledge_base.json` (READ-ONLY DVF 2022 design principles)
- `knowledge/courses/` (READ-ONLY 59 Quạ HD course notes, strictly selective)

Never loads all 59 lessons at once; enforces a strict character budget to keep
token & quota usage minimal.
"""

from __future__ import annotations

import json
import re
from pathlib import Path
from typing import Any, Dict, List, Optional, Sequence, Tuple

from .project_workspace import DEFAULT_WORKSPACE_ROOT


# Keyword -> candidate skill files (relative to knowledge/)
_SKILL_ROUTING_TABLE: Tuple[Tuple[str, Tuple[str, ...], str], ...] = (
    (
        "ps2024_compositing",
        ("ghép", "composite", "poster", "banner", "nhiều ảnh", "mockup", "ipad", "iphone", "chèn", "thêm vật thể", "sản phẩm", "layout"),
        "ps2024/ps2024_multi_image_compositing.md",
    ),
    (
        "ps2024_cookbook",
        ("curves", "levels", "hue", "color", "smart object", "clipping", "mask", "blur", "shadow", "rim", "text", "chữ", "tối", "sáng", "màu"),
        "ps2024/ps2024_action_manager_cookbook.md",
    ),
    (
        "ps2024_human_diff",
        ("sửa tay", "quản lý", "giữ nguyên", "diff", "ctrl+z", "undo", "hoàn tác"),
        "ps2024/ps2024_human_diff_protocol.md",
    ),
    (
        "ps2024_tutorial",
        ("chỉ tao", "hướng dẫn", "tự chỉnh", "dạy", "cách làm", "tutorial", "step", "bước"),
        "ps2024/ps2024_tutorial_coach_rules.md",
    ),
    (
        "skill_01_masking",
        ("tách nền", "mask", "cắt", "viền", "halo", "tóc", "select subject", "cutout"),
        "skills/skill_01_selection_masking.md",
    ),
    (
        "skill_02_lighting",
        ("bóng", "shadow", "ánh sáng", "rim light", "key light", "highlight", "glow", "viền sáng", "hòa trộn", "blend"),
        "skills/skill_02_blending_lighting.md",
    ),
    (
        "skill_03_filters",
        ("blur", "mờ", "nét", "sharpen", "camera raw", "depth", "chiều sâu", "hiệu ứng", "glow"),
        "skills/skill_03_filters_effects.md",
    ),
    (
        "skill_04_retouch",
        ("da", "retouch", "mụn", "xóa vật thể", "dọn", "phục chế", "heal", "clone"),
        "skills/skill_04_retouch_non_destructive.md",
    ),
    (
        "skill_05_grading",
        ("màu", "tone", "blend màu", "grading", "tương phản", "contrast", "brand", "chữ", "typography", "layer"),
        "skills/skill_05_color_grading_psd_structure.md",
    ),
)


class KnowledgeRouter:
    """Routes user prompt + intent to a compact 2–3 skill Context-Diet bundle."""

    def __init__(self, workspace_root: Path | str = DEFAULT_WORKSPACE_ROOT) -> None:
        self.workspace_root = Path(workspace_root)
        self.knowledge_root = self.workspace_root / "knowledge"
        self._shortcuts_cache: Optional[Dict[str, Any]] = None
        self._dvf_cache: Optional[Dict[str, Any]] = None

    def load_shortcuts_ui_map(self) -> Dict[str, Any]:
        """Load `knowledge/ps2024/ps2024_shortcuts_and_ui_map.json` (cached)."""
        if self._shortcuts_cache is None:
            path = self.knowledge_root / "ps2024" / "ps2024_shortcuts_and_ui_map.json"
            if path.exists():
                self._shortcuts_cache = json.loads(path.read_text(encoding="utf-8"))
            else:
                self._shortcuts_cache = {"ui_regions": {}, "tools": [], "common_shortcuts": []}
        return self._shortcuts_cache

    def lookup_tool(self, tool_id_or_shortcut: str) -> Optional[Dict[str, Any]]:
        data = self.load_shortcuts_ui_map()
        q = tool_id_or_shortcut.strip().lower()
        for tool in data.get("tools", []):
            if tool.get("tool_id", "").lower() == q or tool.get("shortcut", "").lower() == q:
                return tool
        for sc in data.get("common_shortcuts", []):
            if sc.get("id", "").lower() == q or sc.get("shortcut", "").lower() == q:
                return sc
        return None

    def _load_dvf_principles(self, max_items: int = 3) -> List[str]:
        if self._dvf_cache is None:
            kb_path = self.knowledge_root / "knowledge_base.json"
            if kb_path.exists():
                try:
                    self._dvf_cache = json.loads(kb_path.read_text(encoding="utf-8"))
                except Exception:
                    self._dvf_cache = {}
            else:
                self._dvf_cache = {}
        principles = self._dvf_cache.get("principles", {})
        snippets: List[str] = []
        for group_key in ("layout", "typography"):
            for item in principles.get(group_key, [])[:2]:
                snippets.append(f"- {item.get('name')}: {item.get('rule')}")
                if len(snippets) >= max_items:
                    return snippets
        return snippets

    def _read_compact_excerpt(self, rel_path: str, max_chars: int = 900) -> str:
        full_path = self.knowledge_root / rel_path
        if not full_path.exists():
            return ""
        text = full_path.read_text(encoding="utf-8", errors="ignore").strip()
        # Strip excessive blank lines to save tokens
        text = re.sub(r"\n{3,}", "\n\n", text)
        if len(text) <= max_chars:
            return text
        return text[:max_chars].rsplit("\n", 1)[0] + "\n..."

    def select_skills(
        self,
        prompt: str,
        intent: str = "design",
        has_human_diff: bool = False,
        attachment_count: int = 0,
        max_skills: int = 3,
        max_total_chars: int = 2800,
    ) -> Dict[str, Any]:
        """Select 2–3 relevant knowledge files and build a strict Context-Diet text block."""
        low = prompt.lower()
        scored: List[Tuple[int, str, str]] = []

        for skill_id, keywords, rel_path in _SKILL_ROUTING_TABLE:
            score = sum(2 for kw in keywords if kw in low)
            # Intent-based boosts
            if intent == "tutorial" and skill_id == "ps2024_tutorial":
                score += 10
            if intent in ("compose", "add_asset") and skill_id == "ps2024_compositing":
                score += 8
            if attachment_count >= 2 and skill_id == "ps2024_compositing":
                score += 6
            if has_human_diff and skill_id == "ps2024_human_diff":
                score += 9
            if intent in ("design", "compose", "edit", "add_asset") and skill_id == "ps2024_cookbook":
                score += 3
            if score > 0:
                scored.append((score, skill_id, rel_path))

        scored.sort(key=lambda item: -item[0])

        # Ensure sensible defaults if prompt was very brief
        if not scored:
            scored = [
                (5, "ps2024_compositing", "ps2024/ps2024_multi_image_compositing.md"),
                (4, "skill_02_lighting", "skills/skill_02_blending_lighting.md"),
            ]

        chosen = scored[:max_skills]
        per_skill_budget = max(550, (max_total_chars - 350) // max(1, len(chosen)))

        sections: List[str] = []
        selected_ids: List[str] = []
        selected_files: List[str] = []
        used_chars = 0

        for _score, skill_id, rel_path in chosen:
            excerpt = self._read_compact_excerpt(rel_path, max_chars=per_skill_budget)
            if not excerpt:
                continue
            block = f"### [{skill_id}] ({rel_path})\n{excerpt}"
            if used_chars + len(block) > max_total_chars and sections:
                break
            sections.append(block)
            selected_ids.append(skill_id)
            selected_files.append(rel_path)
            used_chars += len(block)

        dvf_rules = self._load_dvf_principles(max_items=3)
        remaining = max_total_chars - used_chars - 30
        if dvf_rules and remaining >= 160:
            dvf_block = "### [dvf_2022_core]\n" + "\n".join(dvf_rules)
            if len(dvf_block) > remaining:
                dvf_block = dvf_block[:remaining].rsplit("\n", 1)[0]
            if dvf_block:
                sections.append(dvf_block)

        full_text = "\n\n".join(sections)
        if len(full_text) > max_total_chars:
            full_text = full_text[:max_total_chars].rsplit("\n", 1)[0]

        return {
            "selected_skill_ids": selected_ids,
            "selected_files": selected_files,
            "char_count": len(full_text),
            "context_text": full_text,
        }
