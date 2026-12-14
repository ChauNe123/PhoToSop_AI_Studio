"""Dynamic Brand Guideline Manager (`D:\\PhoToSop_AI_Studio\\brands\\<slug>\\`).

Capabilities:
- Learn & persist any new brand guideline from a reference image + optional
  explicit attributes/logos/fonts into `D:\\PhoToSop_AI_Studio\\brands\\<slug>\\`.
- Automatically extract dominant brand palette Hex colors from the guideline
  image via Pillow + NumPy when explicit palette colors are not supplied.
- Bind `active_brand` into a specific project's `project_meta.json` (100%
  project-isolated; never hardcodes a default brand onto unrelated projects).
- Read-only compatibility import from `knowledge/brands/*.json` without ever
  modifying `knowledge/brands/`.
"""

from __future__ import annotations

import json
import re
import shutil
import unicodedata
from dataclasses import dataclass, field, asdict
from datetime import datetime
from pathlib import Path
from typing import Any, Dict, List, Optional, Sequence, Tuple

import numpy as np
from PIL import Image

from .project_workspace import DEFAULT_WORKSPACE_ROOT, ProjectWorkspace


def _now_iso() -> str:
    return datetime.now().isoformat(timespec="seconds")


def slugify_brand_name(name: str) -> str:
    text = name.strip().replace("đ", "d").replace("Đ", "D")
    text = unicodedata.normalize("NFKD", text).encode("ascii", "ignore").decode("ascii")
    text = re.sub(r"[^a-zA-Z0-9]+", "_", text).strip("_").lower()
    return text or "brand"


def extract_dominant_hex_palette(
    image_path: Path | str,
    top_n: int = 5,
    min_rgb_distance: float = 42.0,
) -> List[str]:
    """Extract distinct dominant Hex colors from a brand guideline image."""
    img = Image.open(image_path).convert("RGB")
    img.thumbnail((256, 256))
    quantized = img.quantize(colors=24, method=Image.Quantize.MEDIANCUT).convert("RGB")
    arr = np.asarray(quantized, dtype=np.int32).reshape(-1, 3)
    colors, counts = np.unique(arr, axis=0, return_counts=True)
    order = np.argsort(-counts)

    selected: List[np.ndarray] = []
    for idx in order:
        c = colors[idx]
        if all(float(np.linalg.norm(c - s)) >= min_rgb_distance for s in selected):
            selected.append(c)
        if len(selected) >= top_n:
            break

    return [f"#{int(c[0]):02X}{int(c[1]):02X}{int(c[2]):02X}" for c in selected]


@dataclass
class BrandProfile:
    brand_slug: str
    name: str
    aliases: List[str] = field(default_factory=list)
    color_palette: Dict[str, str] = field(default_factory=dict)
    extracted_colors: List[str] = field(default_factory=list)
    font_family: str = ""
    font_weights: List[str] = field(default_factory=list)
    lighting_style: str = ""
    imagery_style: str = ""
    brand_voice: str = ""
    graphic_motifs: List[str] = field(default_factory=list)
    do_rules: List[str] = field(default_factory=list)
    dont_rules: List[str] = field(default_factory=list)
    reference_guideline: Optional[str] = None
    logos: List[Dict[str, Any]] = field(default_factory=list)
    fonts: List[str] = field(default_factory=list)
    created_at: str = field(default_factory=_now_iso)
    updated_at: str = field(default_factory=_now_iso)
    schema: str = "ps_studio.brand_profile.v1"

    def to_dict(self) -> Dict[str, Any]:
        return asdict(self)

    @classmethod
    def from_dict(cls, data: Dict[str, Any]) -> "BrandProfile":
        return cls(
            brand_slug=data["brand_slug"],
            name=data["name"],
            aliases=list(data.get("aliases", [])),
            color_palette=dict(data.get("color_palette", {})),
            extracted_colors=list(data.get("extracted_colors", [])),
            font_family=str(data.get("font_family", "")),
            font_weights=list(data.get("font_weights", [])),
            lighting_style=str(data.get("lighting_style", "")),
            imagery_style=str(data.get("imagery_style", "")),
            brand_voice=str(data.get("brand_voice", "")),
            graphic_motifs=list(data.get("graphic_motifs", [])),
            do_rules=list(data.get("do_rules", [])),
            dont_rules=list(data.get("dont_rules", [])),
            reference_guideline=data.get("reference_guideline"),
            logos=list(data.get("logos", [])),
            fonts=list(data.get("fonts", [])),
            created_at=data.get("created_at", _now_iso()),
            updated_at=data.get("updated_at", _now_iso()),
            schema=data.get("schema", "ps_studio.brand_profile.v1"),
        )


class BrandManager:
    """Manages shared brand guidelines under `brands/<slug>/` and per-project bindings."""

    def __init__(self, workspace_root: Path | str = DEFAULT_WORKSPACE_ROOT) -> None:
        self.workspace_root = Path(workspace_root)
        self.brands_root = self.workspace_root / "brands"
        self.brands_root.mkdir(parents=True, exist_ok=True)
        self.workspace = ProjectWorkspace(self.workspace_root)

    def get_brand_dir(self, brand_slug: str) -> Path:
        return self.brands_root / slugify_brand_name(brand_slug)

    def _save_profile(self, profile: BrandProfile) -> Path:
        bdir = self.get_brand_dir(profile.brand_slug)
        bdir.mkdir(parents=True, exist_ok=True)
        (bdir / "logos").mkdir(exist_ok=True)
        (bdir / "fonts").mkdir(exist_ok=True)
        profile.updated_at = _now_iso()
        profile_path = bdir / "brand_profile.json"
        tmp = profile_path.with_suffix(".json.tmp")
        tmp.write_text(json.dumps(profile.to_dict(), ensure_ascii=False, indent=2), encoding="utf-8")
        tmp.replace(profile_path)
        return profile_path

    # ------------------------------------------------------------------
    # Register / Learn Brand from Guideline Image
    # ------------------------------------------------------------------
    def register_brand_from_guideline(
        self,
        name: str,
        guideline_image_path: Optional[Path | str] = None,
        brand_slug: Optional[str] = None,
        aliases: Optional[Sequence[str]] = None,
        color_palette: Optional[Dict[str, str]] = None,
        font_family: str = "",
        font_weights: Optional[Sequence[str]] = None,
        lighting_style: str = "",
        imagery_style: str = "",
        brand_voice: str = "",
        graphic_motifs: Optional[Sequence[str]] = None,
        do_rules: Optional[Sequence[str]] = None,
        dont_rules: Optional[Sequence[str]] = None,
        logo_paths: Optional[Sequence[Path | str]] = None,
        font_paths: Optional[Sequence[Path | str]] = None,
    ) -> BrandProfile:
        """Create or update `brands/<slug>/` from a guideline image + brand attributes."""
        slug = slugify_brand_name(brand_slug or name)
        bdir = self.get_brand_dir(slug)
        bdir.mkdir(parents=True, exist_ok=True)
        logos_dir = bdir / "logos"
        fonts_dir = bdir / "fonts"
        logos_dir.mkdir(exist_ok=True)
        fonts_dir.mkdir(exist_ok=True)

        ref_rel: Optional[str] = None
        extracted_colors: List[str] = []
        if guideline_image_path is not None:
            src_img = Path(guideline_image_path)
            if not src_img.exists():
                raise FileNotFoundError(f"Guideline image not found: {src_img}")
            ext = src_img.suffix.lower() or ".jpg"
            dest_img = bdir / f"reference_guideline{ext}"
            shutil.copy2(src_img, dest_img)
            ref_rel = f"brands/{slug}/{dest_img.name}"
            extracted_colors = extract_dominant_hex_palette(dest_img, top_n=5)

        final_palette = dict(color_palette or {})
        if not final_palette and extracted_colors:
            slot_names = ["primary", "secondary", "accent", "neutral_1", "neutral_2"]
            for slot, hex_code in zip(slot_names, extracted_colors):
                final_palette[slot] = hex_code

        stored_logos: List[Dict[str, Any]] = []
        for lp in logo_paths or []:
            src_l = Path(lp)
            if src_l.exists():
                dst_l = logos_dir / src_l.name
                shutil.copy2(src_l, dst_l)
                stored_logos.append(
                    {
                        "filename": dst_l.name,
                        "path": f"brands/{slug}/logos/{dst_l.name}",
                    }
                )

        stored_fonts: List[str] = []
        for fp in font_paths or []:
            src_f = Path(fp)
            if src_f.exists():
                dst_f = fonts_dir / src_f.name
                shutil.copy2(src_f, dst_f)
                stored_fonts.append(f"brands/{slug}/fonts/{dst_f.name}")

        alias_list = list(dict.fromkeys([name.strip(), slug] + [a.strip() for a in (aliases or []) if a.strip()]))

        profile = BrandProfile(
            brand_slug=slug,
            name=name.strip(),
            aliases=alias_list,
            color_palette=final_palette,
            extracted_colors=extracted_colors,
            font_family=font_family,
            font_weights=list(font_weights or []),
            lighting_style=lighting_style,
            imagery_style=imagery_style,
            brand_voice=brand_voice,
            graphic_motifs=list(graphic_motifs or []),
            do_rules=list(do_rules or []),
            dont_rules=list(dont_rules or []),
            reference_guideline=ref_rel,
            logos=stored_logos,
            fonts=stored_fonts,
        )
        self._save_profile(profile)
        return profile

    def import_from_readonly_knowledge(self, knowledge_brand_json: Path | str) -> BrandProfile:
        """Copy a legacy read-only `knowledge/brands/<x>.json` into `brands/<slug>/` without modifying source."""
        src = Path(knowledge_brand_json)
        data = json.loads(src.read_text(encoding="utf-8"))
        slug = slugify_brand_name(data.get("brand_id") or data.get("name") or src.stem)

        guideline_src: Optional[Path] = None
        if data.get("guideline_source"):
            candidate = self.workspace_root / data["guideline_source"]
            if candidate.exists():
                guideline_src = candidate

        logo_files: List[Path] = []
        for item in data.get("logo_catalog", []):
            rel = item.get("path")
            if rel:
                cand = self.workspace_root / rel
                if cand.exists():
                    logo_files.append(cand)

        font_files: List[Path] = []
        for rel in (data.get("font_files") or {}).values():
            cand = self.workspace_root / rel
            if cand.exists():
                font_files.append(cand)

        return self.register_brand_from_guideline(
            name=data.get("name", slug),
            brand_slug=slug,
            guideline_image_path=guideline_src,
            aliases=data.get("aliases", []),
            color_palette=data.get("color_palette", {}),
            font_family=data.get("font_family", ""),
            font_weights=data.get("font_weights", []),
            imagery_style=data.get("imagery_style", ""),
            brand_voice=data.get("brand_voice", ""),
            graphic_motifs=data.get("graphic_motifs", []),
            do_rules=data.get("do_rules", []),
            dont_rules=data.get("dont_rules", []),
            logo_paths=logo_files,
            font_paths=font_files,
        )

    # ------------------------------------------------------------------
    # Query & Listing
    # ------------------------------------------------------------------
    def get_brand(self, brand_slug: str) -> Optional[BrandProfile]:
        slug = slugify_brand_name(brand_slug)
        pfile = self.brands_root / slug / "brand_profile.json"
        if not pfile.exists():
            return None
        return BrandProfile.from_dict(json.loads(pfile.read_text(encoding="utf-8")))

    def list_brands(self) -> List[BrandProfile]:
        brands: List[BrandProfile] = []
        if not self.brands_root.exists():
            return brands
        for child in sorted(self.brands_root.iterdir()):
            pfile = child / "brand_profile.json"
            if child.is_dir() and pfile.exists():
                try:
                    brands.append(BrandProfile.from_dict(json.loads(pfile.read_text(encoding="utf-8"))))
                except Exception:
                    continue
        return brands

    def find_brand_in_prompt(self, prompt_text: str) -> Optional[BrandProfile]:
        """Match any registered brand by slug, name, or alias mentioned in a user prompt."""
        low = prompt_text.lower()
        for brand in self.list_brands():
            candidates = [brand.brand_slug, brand.name] + list(brand.aliases)
            for token in candidates:
                t = token.strip().lower()
                if t and len(t) >= 2 and t in low:
                    return brand
        return None

    # ------------------------------------------------------------------
    # Per-Project Brand Binding (100% Isolated)
    # ------------------------------------------------------------------
    def bind_brand_to_project(
        self, project_dir: Path | str, brand_slug: str
    ) -> Tuple[Path, BrandProfile]:
        profile = self.get_brand(brand_slug)
        if profile is None:
            raise KeyError(f"Brand {brand_slug!r} not found in {self.brands_root}")
        meta = self.workspace.load_meta(project_dir)
        meta.active_brand = profile.brand_slug
        meta_path = self.workspace.save_meta(project_dir, meta)
        return meta_path, profile

    def unbind_brand_from_project(self, project_dir: Path | str) -> Path:
        meta = self.workspace.load_meta(project_dir)
        meta.active_brand = None
        return self.workspace.save_meta(project_dir, meta)

    def get_project_active_brand(self, project_dir: Path | str) -> Optional[BrandProfile]:
        meta = self.workspace.load_meta(project_dir)
        if not meta.active_brand:
            return None
        return self.get_brand(meta.active_brand)

    # ------------------------------------------------------------------
    # Compact Prompt Context (~12 lines for Context Diet)
    # ------------------------------------------------------------------
    @staticmethod
    def format_brand_prompt_context(profile: Optional[BrandProfile]) -> str:
        if profile is None:
            return ""
        palette_str = ", ".join(f"{k}={v}" for k, v in profile.color_palette.items())
        lines = [
            f"[ACTIVE BRAND GUIDELINE: {profile.name} ({profile.brand_slug})]",
            f"- Palette: {palette_str or ', '.join(profile.extracted_colors)}",
        ]
        if profile.font_family:
            weights = f" ({', '.join(profile.font_weights[:5])})" if profile.font_weights else ""
            lines.append(f"- Typography: {profile.font_family}{weights}")
        if profile.lighting_style:
            lines.append(f"- Lighting: {profile.lighting_style}")
        if profile.imagery_style:
            lines.append(f"- Imagery Style: {profile.imagery_style}")
        if profile.do_rules:
            lines.append("- DO: " + " | ".join(profile.do_rules[:3]))
        if profile.dont_rules:
            lines.append("- DON'T: " + " | ".join(profile.dont_rules[:3]))
        if profile.logos:
            logo_names = ", ".join(item["filename"] for item in profile.logos[:4])
            lines.append(f"- Available Logos: {logo_names}")
        return "\n".join(lines)

    def get_project_brand_prompt_context(self, project_dir: Path | str) -> str:
        return self.format_brand_prompt_context(self.get_project_active_brand(project_dir))
