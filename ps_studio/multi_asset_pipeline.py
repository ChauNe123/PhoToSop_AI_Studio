"""Multi-Asset Compositing Pipeline (3–5+ Images -> 6 Modular PS 2024 Layer Groups).

Used ONLY when the user explicitly requests compositing multiple images/new elements.
Ingests dropped images (background, hero product, secondary props, logo), applies
100% Native Photoshop 2024 `Select Subject` + Non-Destructive `Layer Mask` for cutouts,
and builds the 6-group PSD inside ONE `suspendHistory()` step.
"""

from __future__ import annotations

from dataclasses import dataclass, field
from pathlib import Path
from typing import Any, Dict, List, Optional, Sequence, Tuple

from PIL import Image, ImageDraw, ImageFilter

from .asset_generator import AssetGenerator, _has_meaningful_alpha, create_contact_shadow_png
from .brand_manager import BrandProfile
from .project_workspace import ProjectWorkspace, slugify_project_name
from .ps2024_bridge import PS2024Bridge, STANDARD_GROUPS


def _pick_brand_colors(brand: Optional[BrandProfile]) -> Tuple[str, str, str]:
    """Return (bg_dark_hex, accent_hex, text_light_hex) from active brand or sleek default."""
    bg_dark = "#0B111A"
    accent = "#00FF76"
    text_light = "#FFFFFF"
    if not brand:
        return bg_dark, accent, text_light
    pal = brand.color_palette or {}
    bg_dark = pal.get("primary_dark") or pal.get("primary") or bg_dark
    accent = (
        pal.get("accent_primary")
        or pal.get("accent")
        or pal.get("secondary")
        or (brand.extracted_colors[1] if len(brand.extracted_colors) > 1 else accent)
    )
    text_light = pal.get("neutral_light") or text_light
    return bg_dark, accent, text_light


def _pick_brand_font_ps_name(brand: Optional[BrandProfile]) -> str:
    """Return a safe Photoshop PostScript font name (falls back gracefully inside bridge)."""
    if brand and brand.font_family:
        fam = brand.font_family.strip()
        if "poppins" in fam.lower():
            return "FZPoppins-Bold"
        return fam.replace(" ", "") + "-Bold"
    return "Arial-BoldMT"


def _create_atmosphere_glow_png(
    output_path: Path,
    hex_color: str,
    width: int = 800,
    height: int = 800,
) -> Path:
    """Create a smooth radial ambient glow PNG for Group `[04] ATMOSPHERE & LIGHT EFFECTS`."""
    h = hex_color.strip().lstrip("#")
    if len(h) == 3:
        h = "".join(c * 2 for c in h)
    r, g, b = int(h[0:2], 16), int(h[2:4], 16), int(h[4:6], 16)
    img = Image.new("RGBA", (width, height), (0, 0, 0, 0))
    draw = ImageDraw.Draw(img)
    margin = int(width * 0.22)
    draw.ellipse([margin, margin, width - margin, height - margin], fill=(r, g, b, 155))
    img = img.filter(ImageFilter.GaussianBlur(radius=max(32, width // 8)))
    output_path.parent.mkdir(parents=True, exist_ok=True)
    img.save(output_path, "PNG")
    return output_path


@dataclass
class AssetSpec:
    path: Path
    role: str = "auto"  # "background" | "hero" | "secondary" | "logo" | "auto"
    name: Optional[str] = None
    needs_cutout: Optional[bool] = None


@dataclass
class CompositeResult:
    ok: bool
    history_name: str
    steps_count: int
    placed_subjects: List[Dict[str, Any]] = field(default_factory=list)
    cutout_files: List[str] = field(default_factory=list)
    batch_result: Dict[str, Any] = field(default_factory=dict)


class MultiAssetPipeline:
    """Orchestrates multi-image compositing into 6 standard Photoshop 2024 layer groups."""

    def __init__(
        self,
        workspace: ProjectWorkspace,
        asset_gen: Optional[AssetGenerator] = None,
    ) -> None:
        self.workspace = workspace
        self.asset_gen = asset_gen or AssetGenerator(workspace.workspace_root)

    @staticmethod
    def _classify_assets(specs: Sequence[AssetSpec]) -> Dict[str, List[AssetSpec]]:
        """Assign roles cleanly when specs have `role='auto'`."""
        grouped: Dict[str, List[AssetSpec]] = {
            "background": [],
            "hero": [],
            "secondary": [],
            "logo": [],
        }
        auto_queue: List[AssetSpec] = []

        for sp in specs:
            r = (sp.role or "auto").lower()
            if r in grouped:
                grouped[r].append(sp)
                continue
            lname = sp.path.stem.lower()
            if any(k in lname for k in ("bg", "background", "nen", "nền", "backdrop", "scene")):
                grouped["background"].append(sp)
            elif any(k in lname for k in ("logo", "brand", "icon", "badge")):
                grouped["logo"].append(sp)
            else:
                auto_queue.append(sp)

        # If 3+ auto items and no explicit background, keep first as hero, rest as secondary
        # (unless user explicitly marked a background)
        for idx, sp in enumerate(auto_queue):
            if not grouped["hero"] and idx == 0:
                grouped["hero"].append(sp)
            else:
                grouped["secondary"].append(sp)

        return grouped

    def compose_multi_assets(
        self,
        bridge: PS2024Bridge,
        project_dir: Path | str,
        asset_specs: Sequence[AssetSpec],
        headline: Optional[str] = None,
        subheadline: Optional[str] = None,
        cta_text: Optional[str] = None,
        brand: Optional[BrandProfile] = None,
        history_name: str = "AI: Multi-Asset Modular Composite",
        blur_background_px: float = 6.0,
        ingest_inputs: bool = True,
    ) -> CompositeResult:
        """Cut out subjects via 100% Native PS 2024 Select Subject + Layer Mask and assemble 6-group PSD."""
        pdir = Path(project_dir)
        fp = bridge.get_layer_tree_fingerprint()
        doc_w = int(fp.get("width", 1080))
        doc_h = int(fp.get("height", 1080))

        bg_dark_hex, accent_hex, text_light_hex = _pick_brand_colors(brand)
        font_ps = _pick_brand_font_ps_name(brand)

        # 1. Optionally ingest copies into inputs/
        normalized_specs: List[AssetSpec] = []
        for sp in asset_specs:
            src = Path(sp.path)
            if ingest_inputs and src.parent.resolve() != (pdir / "inputs").resolve():
                ingested = self.workspace.ingest_input_file(pdir, src)
                normalized_specs.append(
                    AssetSpec(
                        path=ingested,
                        role=sp.role,
                        name=sp.name or src.stem,
                        needs_cutout=sp.needs_cutout,
                    )
                )
            else:
                normalized_specs.append(sp)

        buckets = self._classify_assets(normalized_specs)
        ops: List[Dict[str, Any]] = [{"op": "ensure_standard_groups"}]
        cutout_files: List[str] = []
        placed_subjects: List[Dict[str, Any]] = []

        # ------------------------------------------------------------------
        # GROUP [01]: BACKGROUND & ENVIRONMENT
        # ------------------------------------------------------------------
        if buckets["background"]:
            bg_spec = buckets["background"][0]
            bg_w, bg_h = Image.open(bg_spec.path).size
            # Scale to cover canvas completely
            scale = max(doc_w / max(1, bg_w), doc_h / max(1, bg_h))
            cover_w = bg_w * scale
            cover_h = bg_h * scale
            ops.append(
                {
                    "op": "place_smart_object",
                    "file_path": str(bg_spec.path),
                    "name": f"BG_{slugify_project_name(bg_spec.name or bg_spec.path.stem)}",
                    "group_name": STANDARD_GROUPS[0],
                    "width": cover_w,
                    "height": cover_h,
                    "x": (doc_w - cover_w) / 2.0,
                    "y": (doc_h - cover_h) / 2.0,
                    "save_as": "bg_so",
                }
            )
            if blur_background_px > 0:
                ops.append(
                    {"op": "gaussian_blur", "target_ref": "bg_so", "radius": float(blur_background_px)}
                )
            ops.append(
                {
                    "op": "curves",
                    "name": "BG_Depth_Darken",
                    "points": [[0, 0], [128, 102], [255, 235]],
                    "target_ref": "bg_so",
                    "clipping_mask": True,
                }
            )
        else:
            ops.append(
                {
                    "op": "solid_color",
                    "hex_color": bg_dark_hex,
                    "name": "BG_Brand_Base",
                    "group_name": STANDARD_GROUPS[0],
                }
            )

        # ------------------------------------------------------------------
        # GROUP [02] SHADOWS & GROUP [03] MAIN SUBJECTS (SMART OBJECTS)
        # ------------------------------------------------------------------
        all_subjects: List[Tuple[str, AssetSpec]] = []
        for sp in buckets["hero"]:
            all_subjects.append(("hero", sp))
        for sp in buckets["secondary"]:
            all_subjects.append(("secondary", sp))

        sec_count = len(buckets["secondary"])
        sec_idx = 0

        for idx, (role_tag, sp) in enumerate(all_subjects):
            slug = slugify_project_name(sp.name or sp.path.stem)
            should_cut = sp.needs_cutout if sp.needs_cutout is not None else True

            asset_file = sp.path
            out_w, out_h = Image.open(sp.path).size
            use_native_cutout = bool(should_cut and not _has_meaningful_alpha(asset_file))
            if use_native_cutout:
                cutout_files.append(str(asset_file))

            aspect = (out_h / out_w) if out_w > 0 else 1.0

            # Rule-of-thirds / balanced staging geometry
            if role_tag == "hero":
                target_w = doc_w * (0.46 if sec_count > 0 else 0.54)
                target_h = target_w * aspect
                max_h = doc_h * 0.54
                if target_h > max_h:
                    target_h = max_h
                    target_w = target_h / max(0.05, aspect)
                tx = (doc_w - target_w) / 2.0
                ty = doc_h * 0.62 - target_h / 2.0
            else:
                target_w = doc_w * (0.24 if sec_count <= 2 else 0.20)
                target_h = target_w * aspect
                max_h = doc_h * 0.32
                if target_h > max_h:
                    target_h = max_h
                    target_w = target_h / max(0.05, aspect)
                # Alternate left & right flanks symmetrically around hero
                side = -1 if (sec_idx % 2 == 0) else 1
                tier = sec_idx // 2
                center_x = doc_w * (0.20 if side < 0 else 0.80)
                center_y = doc_h * (0.64 - tier * 0.16)
                tx = max(doc_w * 0.05, min(doc_w * 0.95 - target_w, center_x - target_w / 2.0))
                ty = max(doc_h * 0.25, min(doc_h * 0.88 - target_h, center_y - target_h / 2.0))
                sec_idx += 1

            # Contact Shadow in Group [02]
            shadow_png = pdir / "assets" / "cutouts" / f"shadow_{slug.lower()}.png"
            create_contact_shadow_png(
                shadow_png,
                width=max(200, int(target_w * 1.12)),
                height=max(64, int(target_w * 0.22)),
            )
            sh_w = target_w * 1.06
            sh_x = tx - (sh_w - target_w) / 2.0
            sh_y = ty + target_h - (sh_w * 0.13)
            ops.append(
                {
                    "op": "place_smart_object",
                    "file_path": str(shadow_png),
                    "name": f"Shadow_{slug}",
                    "group_name": STANDARD_GROUPS[1],
                    "width": sh_w,
                    "x": sh_x,
                    "y": sh_y,
                    "opacity": 74.0 if role_tag == "hero" else 58.0,
                    "blend_mode": "multiply",
                }
            )

            # Subject Smart Object in Group [03]
            ref_key = f"subj_{idx}"
            layer_name = f"Subject_{idx + 1:02d}_{slug}"
            ops.append(
                {
                    "op": "place_smart_object",
                    "file_path": str(asset_file),
                    "name": layer_name,
                    "group_name": STANDARD_GROUPS[2],
                    "width": target_w,
                    "x": tx,
                    "y": ty,
                    "save_as": ref_key,
                }
            )
            if use_native_cutout:
                ops.append(
                    {
                        "op": "select_subject_mask",
                        "target_ref": ref_key,
                        "duplicate_if_background": False,
                        "hide_background": False,
                    }
                )
            else:
                ops.append({"op": "add_layer_mask", "target_ref": ref_key, "reveal_all": True})
            ops.append(
                {
                    "op": "layer_style",
                    "target_ref": ref_key,
                    "outer_glow": {
                        "color": accent_hex,
                        "opacity": 32.0 if role_tag == "hero" else 20.0,
                        "size": 20.0 if role_tag == "hero" else 12.0,
                    },
                }
            )
            ops.append(
                {
                    "op": "curves",
                    "name": f"Curves_Light_{slug}",
                    "points": [[0, 4], [128, 134], [255, 252]],
                    "target_ref": ref_key,
                    "clipping_mask": True,
                    "save_as": f"crv_{idx}",
                }
            )
            ops.append(
                {
                    "op": "hue_saturation",
                    "name": f"ColorMatch_{slug}",
                    "hue": 0,
                    "saturation": 5,
                    "lightness": 0,
                    "target_ref": f"crv_{idx}",
                    "clipping_mask": True,
                }
            )
            placed_subjects.append(
                {
                    "role": role_tag,
                    "layer_name": layer_name,
                    "cutout_path": str(asset_file),
                    "bounds_planned": [round(tx), round(ty), round(tx + target_w), round(ty + target_h)],
                }
            )

        # ------------------------------------------------------------------
        # GROUP [04]: ATMOSPHERE & LIGHT EFFECTS
        # ------------------------------------------------------------------
        glow_png = pdir / "assets" / "generated" / "atmosphere_key_glow.png"
        _create_atmosphere_glow_png(glow_png, hex_color=accent_hex, width=720, height=720)
        glow_w = doc_w * 0.72
        ops.append(
            {
                "op": "place_smart_object",
                "file_path": str(glow_png),
                "name": "KeyLight_Atmosphere_Glow",
                "group_name": STANDARD_GROUPS[3],
                "width": glow_w,
                "x": (doc_w - glow_w) / 2.0,
                "y": doc_h * 0.24,
                "opacity": 38.0,
                "blend_mode": "screen",
            }
        )

        # ------------------------------------------------------------------
        # GROUP [05]: TYPOGRAPHY & BADGES (Editable Vietnamese Text + Logo)
        # ------------------------------------------------------------------
        if buckets["logo"]:
            logo_sp = buckets["logo"][0]
            logo_w = doc_w * 0.18
            ops.append(
                {
                    "op": "place_smart_object",
                    "file_path": str(logo_sp.path),
                    "name": f"Logo_{slugify_project_name(logo_sp.name or logo_sp.path.stem)}",
                    "group_name": STANDARD_GROUPS[4],
                    "width": logo_w,
                    "x": doc_w * 0.06,
                    "y": doc_h * 0.05,
                }
            )

        if headline:
            hl_size = max(36, round(doc_w * 0.058))
            ops.append(
                {
                    "op": "add_text",
                    "text": headline,
                    "name": "Headline_Main",
                    "group_name": STANDARD_GROUPS[4],
                    "x": doc_w * 0.5,
                    "y": doc_h * 0.17,
                    "font_name": font_ps,
                    "font_size": hl_size,
                    "hex_color": text_light_hex,
                    "alignment": "center",
                    "save_as": "hl_layer",
                }
            )
            ops.append(
                {
                    "op": "layer_style",
                    "target_ref": "hl_layer",
                    "drop_shadow": {"color": "#000000", "opacity": 72, "angle": 120, "distance": 8, "size": 16},
                }
            )

        if subheadline:
            sub_size = max(20, round(doc_w * 0.026))
            ops.append(
                {
                    "op": "add_text",
                    "text": subheadline,
                    "name": "Subheadline_Info",
                    "group_name": STANDARD_GROUPS[4],
                    "x": doc_w * 0.5,
                    "y": doc_h * 0.24,
                    "font_name": font_ps,
                    "font_size": sub_size,
                    "hex_color": accent_hex,
                    "alignment": "center",
                }
            )

        if cta_text:
            cta_size = max(20, round(doc_w * 0.024))
            ops.append(
                {
                    "op": "add_text",
                    "text": cta_text,
                    "name": "CTA_Badge_Text",
                    "group_name": STANDARD_GROUPS[4],
                    "x": doc_w * 0.5,
                    "y": doc_h * 0.93,
                    "font_name": font_ps,
                    "font_size": cta_size,
                    "hex_color": accent_hex,
                    "alignment": "center",
                }
            )

        # ------------------------------------------------------------------
        # GROUP [06]: GLOBAL COLOR GRADING (Visual Cohesion)
        # ------------------------------------------------------------------
        ops.append(
            {
                "op": "curves",
                "name": "Global_Contrast_Curves",
                "points": [[0, 0], [64, 58], [192, 200], [255, 255]],
                "group_name": STANDARD_GROUPS[5],
                "opacity": 60.0,
            }
        )
        ops.append(
            {
                "op": "color_balance",
                "name": "Global_Color_Cohesion",
                "shadows": [-4, 2, 4],
                "midtones": [0, 3, -2],
                "highlights": [3, 2, -3],
                "group_name": STANDARD_GROUPS[5],
                "opacity": 55.0,
            }
        )

        batch_res = bridge.execute_batch(history_name, ops)
        return CompositeResult(
            ok=True,
            history_name=history_name,
            steps_count=int(batch_res.get("steps_count", len(ops))),
            placed_subjects=placed_subjects,
            cutout_files=cutout_files,
            batch_result=batch_res,
        )
