"""Asset Generator -> 100% Native Photoshop 2024 Smart Object + Select Subject Mask Pipeline.

Used ONLY when the user explicitly requests creating/generating new graphic elements
(icons, arrows, mockups, new backgrounds) or compositing multiple assets:
1. Acquire/generate new element (local dropped file -> pluggable Image Gen API -> local studio render).
2. Place Embedded Smart Object into Photoshop 2024 Group `[03] MAIN SUBJECTS (SMART OBJECTS)`
   and apply 100% Native Photoshop 2024 `Select Subject` (`autoCutout`) + Non-Destructive
   `Layer Mask` (editable with Brush B) + synced Contact Shadow in `[02]` + clipped lighting
   — all inside ONE `suspendHistory()` step (1 Ctrl+Z undoes cleanly).
"""

from __future__ import annotations

import base64
import json
import os
import shutil
import urllib.error
import urllib.request
from dataclasses import dataclass
from pathlib import Path
from typing import Any, Dict, List, Optional, Tuple

import numpy as np
from PIL import Image, ImageDraw, ImageFilter

from .brain_provider import (
    DEFAULT_GEMINI_CRED_TARGET,
    DEFAULT_IMAGE_CRED_TARGET,
    GEMINI_CRED_TARGETS,
    WinCredStore,
)
from .brand_manager import BrandProfile
from .project_workspace import DEFAULT_WORKSPACE_ROOT, slugify_project_name
from .ps2024_bridge import PS2024Bridge, STANDARD_GROUPS


def _hex_to_rgb(hex_color: str, fallback: Tuple[int, int, int] = (0, 255, 118)) -> Tuple[int, int, int]:
    try:
        h = hex_color.strip().lstrip("#")
        if len(h) == 3:
            h = "".join(c * 2 for c in h)
        if len(h) == 6:
            return int(h[0:2], 16), int(h[2:4], 16), int(h[4:6], 16)
    except Exception:
        pass
    return fallback


def _has_meaningful_alpha(image_path: Path) -> bool:
    """Return True if PNG already has transparent background pixels (>5% transparent)."""
    try:
        img = Image.open(image_path)
        if img.mode not in ("RGBA", "LA"):
            return False
        alpha = np.asarray(img.getchannel("A"))
        transparent_ratio = float((alpha < 20).mean())
        return transparent_ratio > 0.05
    except Exception:
        return False


def create_contact_shadow_png(
    output_path: Path,
    width: int = 600,
    height: int = 160,
    darkness: int = 215,
) -> Path:
    """Generate a smooth elliptical contact shadow PNG for Group `[02] SHADOWS`."""
    img = Image.new("RGBA", (width, height), (0, 0, 0, 0))
    draw = ImageDraw.Draw(img)
    pad_x = int(width * 0.14)
    pad_y = int(height * 0.24)
    draw.ellipse([pad_x, pad_y, width - pad_x, height - pad_y], fill=(0, 0, 0, darkness))
    blur_r = max(8, min(width, height) // 7)
    img = img.filter(ImageFilter.GaussianBlur(radius=blur_r))
    output_path.parent.mkdir(parents=True, exist_ok=True)
    img.save(output_path, "PNG")
    return output_path


def _render_local_studio_mockup_raw(
    output_path: Path,
    prompt: str,
    brand: Optional[BrandProfile] = None,
) -> Path:
    """Render a clean studio device mockup on solid backdrop for native PS 2024 Select Subject."""
    low = prompt.lower()
    is_phone = any(k in low for k in ("iphone", "phone", "điện thoại", "mobile"))
    accent_hex = "#00FF76"
    dark_hex = "#0B111A"
    if brand:
        palette = brand.color_palette or {}
        accent_hex = (
            palette.get("accent_primary")
            or palette.get("accent")
            or (brand.extracted_colors[1] if len(brand.extracted_colors) > 1 else accent_hex)
        )
        dark_hex = palette.get("primary_dark") or palette.get("primary") or dark_hex
    accent_rgb = _hex_to_rgb(accent_hex, (0, 255, 118))
    dark_rgb = _hex_to_rgb(dark_hex, (11, 17, 26))

    # Render onto a neutral light studio backdrop so RMBG-1.4 cleanly separates the device
    W, H = 960, 960
    canvas = Image.new("RGB", (W, H), (242, 244, 248))
    draw = ImageDraw.Draw(canvas)

    if is_phone:
        bx0, by0, bx1, by1 = 295, 110, 665, 850
        radius = 54
        bezel = 18
    else:
        # iPad Pro / Tablet mockup
        bx0, by0, bx1, by1 = 150, 210, 810, 750
        radius = 40
        bezel = 22

    # Metallic outer chassis + dark glass frame
    draw.rounded_rectangle([bx0 - 6, by0 - 6, bx1 + 6, by1 + 6], radius=radius + 4, fill=(140, 148, 162))
    draw.rounded_rectangle([bx0, by0, bx1, by1], radius=radius, fill=(18, 22, 28))

    # Screen interior
    sx0, sy0, sx1, sy1 = bx0 + bezel, by0 + bezel, bx1 - bezel, by1 - bezel
    draw.rounded_rectangle([sx0, sy0, sx1, sy1], radius=max(12, radius - 14), fill=dark_rgb)

    # Stylized UI elements inside screen matching brand palette
    sw, sh = sx1 - sx0, sy1 - sy0
    # Top glowing status bar / header pill
    draw.rounded_rectangle(
        [sx0 + int(sw * 0.08), sy0 + int(sh * 0.10), sx0 + int(sw * 0.56), sy0 + int(sh * 0.18)],
        radius=12,
        fill=accent_rgb,
    )
    # Main card / map route visualization
    draw.rounded_rectangle(
        [sx0 + int(sw * 0.08), sy0 + int(sh * 0.25), sx1 - int(sw * 0.08), sy0 + int(sh * 0.68)],
        radius=20,
        fill=(26, 36, 50),
        outline=accent_rgb,
        width=4,
    )
    # Dynamic curved accent route line inside card
    draw.line(
        [
            (sx0 + int(sw * 0.16), sy0 + int(sh * 0.58)),
            (sx0 + int(sw * 0.42), sy0 + int(sh * 0.36)),
            (sx0 + int(sw * 0.68), sy0 + int(sh * 0.52)),
            (sx0 + int(sw * 0.84), sy0 + int(sh * 0.32)),
        ],
        fill=accent_rgb,
        width=10,
    )
    # Bottom CTA button
    draw.rounded_rectangle(
        [sx0 + int(sw * 0.08), sy0 + int(sh * 0.75), sx1 - int(sw * 0.08), sy0 + int(sh * 0.89)],
        radius=16,
        fill=accent_rgb,
    )
    # Subtle glass reflection highlight
    draw.polygon(
        [(sx0, sy0), (sx0 + int(sw * 0.38), sy0), (sx0 + int(sw * 0.14), sy1), (sx0, sy1)],
        fill=(38, 48, 64),
    )

    output_path.parent.mkdir(parents=True, exist_ok=True)
    canvas.save(output_path, "PNG")
    return output_path


@dataclass
class CutoutResult:
    ok: bool
    source_path: Path
    cutout_path: Path
    needs_native_ps_cutout: bool
    output_size: Tuple[int, int]
    error: Optional[str] = None


@dataclass
class AssetPipelineResult:
    ok: bool
    provider: str
    raw_path: Path
    cutout_path: Path
    shadow_path: Optional[Path] = None
    ps_batch_result: Optional[Dict[str, Any]] = None
    smart_object_id: Optional[int] = None
    error: Optional[str] = None


class AssetGenerator:
    """Generates/acquires new graphic assets & places into PS 2024 with native Select Subject Mask."""

    def __init__(self, workspace_root: Path | str = DEFAULT_WORKSPACE_ROOT) -> None:
        self.workspace_root = Path(workspace_root)

    def prepare_asset_file(
        self,
        source_path: Path | str,
        output_path: Path | str,
        require_cutout: bool = True,
    ) -> CutoutResult:
        """Stage asset PNG and flag whether Photoshop 2024 native Select Subject Mask is needed."""
        src = Path(source_path).resolve()
        out = Path(output_path).resolve()
        if not src.exists():
            raise FileNotFoundError(f"Source image not found: {src}")

        out.parent.mkdir(parents=True, exist_ok=True)
        if src != out:
            shutil.copy2(src, out)
        w, h = Image.open(out).size
        has_alpha = _has_meaningful_alpha(out)
        return CutoutResult(
            ok=True,
            source_path=src,
            cutout_path=out,
            needs_native_ps_cutout=bool(require_cutout and not has_alpha),
            output_size=(w, h),
        )

    # ------------------------------------------------------------------
    # Step 3: Pluggable Image Generation (Imagen / OpenAI / Local Studio Mockup)
    # ------------------------------------------------------------------
    def _resolve_image_api_key(self) -> Tuple[Optional[str], Optional[str]]:
        """Check Windows Credential Manager & env for Imagen (Gemini) or OpenAI image key."""
        cred_targets = [(DEFAULT_IMAGE_CRED_TARGET, "imagen")] + [
            (t, "imagen") for t in GEMINI_CRED_TARGETS
        ]
        for target, kind in cred_targets:
            val = WinCredStore.get_secret(target)
            if val and val.strip():
                return kind, val.strip()
        if os.environ.get("OPENAI_API_KEY", "").strip():
            return "openai", os.environ["OPENAI_API_KEY"].strip()
        if os.environ.get("IMAGEN_API_KEY", "").strip():
            return "imagen", os.environ["IMAGEN_API_KEY"].strip()
        return None, None

    def _generate_via_imagen_api(self, prompt: str, api_key: str, out_path: Path) -> bool:
        url = (
            "https://generativelanguage.googleapis.com/v1beta/models/"
            f"imagen-3.0-generate-002:predict?key={api_key}"
        )
        payload = {
            "instances": [{"prompt": f"{prompt}, isolated on clean solid neutral white studio background, product photography, sharp focus"}],
            "parameters": {"sampleCount": 1, "aspectRatio": "1:1"},
        }
        req = urllib.request.Request(
            url,
            data=json.dumps(payload).encode("utf-8"),
            headers={"Content-Type": "application/json"},
            method="POST",
        )
        try:
            with urllib.request.urlopen(req, timeout=60) as resp:
                body = json.loads(resp.read().decode("utf-8"))
            b64 = body["predictions"][0]["bytesBase64Encoded"]
            out_path.parent.mkdir(parents=True, exist_ok=True)
            out_path.write_bytes(base64.b64decode(b64))
            return True
        except Exception:
            return False

    def _generate_via_openai_api(self, prompt: str, api_key: str, out_path: Path) -> bool:
        url = "https://api.openai.com/v1/images/generations"
        payload = {
            "model": "gpt-image-1",
            "prompt": f"{prompt}, isolated cleanly on solid studio background, commercial product photography",
            "size": "1024x1024",
        }
        req = urllib.request.Request(
            url,
            data=json.dumps(payload).encode("utf-8"),
            headers={
                "Content-Type": "application/json",
                "Authorization": f"Bearer {api_key}",
            },
            method="POST",
        )
        try:
            with urllib.request.urlopen(req, timeout=75) as resp:
                body = json.loads(resp.read().decode("utf-8"))
            b64 = body["data"][0]["b64_json"]
            out_path.parent.mkdir(parents=True, exist_ok=True)
            out_path.write_bytes(base64.b64decode(b64))
            return True
        except Exception:
            return False

    def acquire_asset(
        self,
        project_dir: Path | str,
        asset_name: str,
        prompt: str = "",
        local_source_path: Optional[Path | str] = None,
        brand: Optional[BrandProfile] = None,
        allow_remote_api: bool = True,
        require_cutout: bool = True,
    ) -> Tuple[str, Path, CutoutResult]:
        """Acquire/generate raw asset (local file -> remote API -> local mockup) for native PS 2024 placement."""
        pdir = Path(project_dir)
        slug = slugify_project_name(asset_name).lower()

        if local_source_path is not None:
            src = Path(local_source_path)
            if not src.exists():
                raise FileNotFoundError(f"Local asset not found: {src}")
            cutouts_dir = pdir / "assets" / "cutouts"
            cutouts_dir.mkdir(parents=True, exist_ok=True)
            staged_out = cutouts_dir / f"{slug}_staged.png"
            cut_res = self.prepare_asset_file(src, staged_out, require_cutout=require_cutout)
            return "local_input", src, cut_res

        gen_dir = pdir / "assets" / "generated"
        gen_dir.mkdir(parents=True, exist_ok=True)
        raw_out = gen_dir / f"{slug}_raw.png"

        provider_used = "local_studio_mockup"
        if allow_remote_api and prompt:
            api_kind, api_key = self._resolve_image_api_key()
            if api_kind == "imagen" and api_key:
                if self._generate_via_imagen_api(prompt, api_key, raw_out):
                    provider_used = "imagen_api"
            elif api_kind == "openai" and api_key:
                if self._generate_via_openai_api(prompt, api_key, raw_out):
                    provider_used = "openai_gpt_image_1"

        if not raw_out.exists():
            _render_local_studio_mockup_raw(raw_out, prompt=prompt or asset_name, brand=brand)
            provider_used = "local_studio_mockup"

        cut_res = self.prepare_asset_file(raw_out, raw_out, require_cutout=require_cutout)
        return provider_used, raw_out, cut_res

    # ------------------------------------------------------------------
    # Place Smart Object into PS 2024 Group [03] + Native Select Subject Mask + Shadow
    # ------------------------------------------------------------------
    def generate_and_place_in_photoshop(
        self,
        bridge: PS2024Bridge,
        project_dir: Path | str,
        asset_name: str,
        prompt: str = "",
        local_source_path: Optional[Path | str] = None,
        brand: Optional[BrandProfile] = None,
        x: Optional[float] = None,
        y: Optional[float] = None,
        width: Optional[float] = None,
        replace_layer_id: Optional[int] = None,
        rim_light_hex: Optional[str] = None,
        allow_remote_api: bool = True,
        history_label: Optional[str] = None,
    ) -> AssetPipelineResult:
        """Full end-to-end pipeline: Acquire/Gen -> PS Smart Object + Native Select Subject Mask + Shadow."""
        pdir = Path(project_dir)
        provider_used, raw_path, cut_res = self.acquire_asset(
            project_dir=pdir,
            asset_name=asset_name,
            prompt=prompt,
            local_source_path=local_source_path,
            brand=brand,
            allow_remote_api=allow_remote_api,
            require_cutout=True,
        )
        if not cut_res.ok:
            return AssetPipelineResult(
                ok=False,
                provider=provider_used,
                raw_path=raw_path,
                cutout_path=cut_res.cutout_path,
                error=f"Asset staging failed: {cut_res.error}",
            )

        # Inspect canvas dimensions (and target replacement bounds if replacing an existing layer)
        fp = bridge.get_layer_tree_fingerprint()
        doc_w = int(fp.get("width", 1080))
        doc_h = int(fp.get("height", 1080))

        if replace_layer_id is not None:
            for lyr in fp.get("layers", []):
                if lyr.get("id") == replace_layer_id:
                    b = lyr.get("bounds") or [0, 0, 0, 0]
                    bw, bh = b[2] - b[0], b[3] - b[1]
                    if bw > 20 and bh > 20:
                        width = width or bw
                        x = x if x is not None else b[0]
                        y = y if y is not None else b[1]
                    break

        target_w = float(width or round(doc_w * 0.48))
        cw, ch = cut_res.output_size
        aspect = (ch / cw) if cw > 0 else 1.0
        target_h = target_w * aspect
        target_x = float(x if x is not None else round((doc_w - target_w) / 2.0))
        target_y = float(y if y is not None else round((doc_h - target_h) * 0.56))

        # Determine synced rim-light accent color from brand or default
        accent_hex = rim_light_hex or "#00FF76"
        if not rim_light_hex and brand:
            pal = brand.color_palette or {}
            accent_hex = (
                pal.get("accent_primary")
                or pal.get("accent")
                or (brand.extracted_colors[0] if brand.extracted_colors else accent_hex)
            )

        # Create matching Contact Shadow PNG in assets/generated/
        slug = slugify_project_name(asset_name).lower()
        shadow_png = pdir / "assets" / "generated" / f"{slug}_contact_shadow.png"
        create_contact_shadow_png(shadow_png, width=max(240, int(target_w * 1.15)), height=max(80, int(target_w * 0.24)))

        shadow_w = target_w * 1.08
        shadow_x = target_x - (shadow_w - target_w) / 2.0
        shadow_y = target_y + target_h - (shadow_w * 0.14)

        layer_stem = slugify_project_name(asset_name)
        ops: List[Dict[str, Any]] = [
            {"op": "ensure_standard_groups"},
            # Contact Shadow in Group [02] (Multiply, 72% inside single suspendHistory)
            {
                "op": "place_smart_object",
                "file_path": str(shadow_png),
                "name": f"Shadow_{layer_stem}",
                "group_name": STANDARD_GROUPS[1],
                "width": shadow_w,
                "x": shadow_x,
                "y": shadow_y,
                "opacity": 72.0,
                "blend_mode": "multiply",
                "save_as": "shadow_layer",
            },
            # Main Subject Smart Object in Group [03]
            {
                "op": "place_smart_object",
                "file_path": str(cut_res.cutout_path),
                "name": f"Subject_{layer_stem}",
                "group_name": STANDARD_GROUPS[2],
                "width": target_w,
                "x": target_x,
                "y": target_y,
                "save_as": "subject_so",
            },
            # Native PS 2024 Select Subject + Layer Mask (when opaque) or Reveal-All Mask (when already transparent)
            (
                {
                    "op": "select_subject_mask",
                    "target_ref": "subject_so",
                    "duplicate_if_background": False,
                    "hide_background": False,
                }
                if cut_res.needs_native_ps_cutout
                else {"op": "add_layer_mask", "target_ref": "subject_so", "reveal_all": True}
            ),
            # Subtle brand-colored Rim Glow Layer Style on Smart Object
            {
                "op": "layer_style",
                "target_ref": "subject_so",
                "outer_glow": {"color": accent_hex, "opacity": 38.0, "size": 22.0},
            },
            # Clipped Curves for lighting match
            {
                "op": "curves",
                "name": f"Curves_Light_{layer_stem}",
                "points": [[0, 4], [128, 134], [255, 252]],
                "target_ref": "subject_so",
                "clipping_mask": True,
                "save_as": "curves_clip",
            },
            # Clipped Color Balance / Rim tint sync
            {
                "op": "hue_saturation",
                "name": f"ColorMatch_{layer_stem}",
                "hue": 0,
                "saturation": 6,
                "lightness": 0,
                "target_ref": "curves_clip",
                "clipping_mask": True,
            },
        ]

        # Hide replaced layer non-destructively (if requested)
        if replace_layer_id is not None:
            try:
                bridge.set_layer_properties(replace_layer_id, visible=False)
            except Exception:
                pass

        batch_res = bridge.execute_batch(
            history_label or f"AI: Insert Asset {layer_stem}",
            ops,
        )

        so_meta = (batch_res.get("vars") or {}).get("subject_so") or {}
        return AssetPipelineResult(
            ok=True,
            provider=provider_used,
            raw_path=raw_path,
            cutout_path=cut_res.cutout_path,
            shadow_path=shadow_png,
            ps_batch_result=batch_res,
            smart_object_id=so_meta.get("id"),
        )
