"""Live V4.2.1 Verification Suite — agy CLI Headless + Anti-Stacking + Ad-Hoc qc_audit (NO MOCK).

Verifies all 4 V4.2.1 deliverables live on Adobe Photoshop 2024:
  1. `agy` CLI installed & detected by `BrainProvider().probe_providers()` with
     `active_provider == "agy_cli"` and valid version.
  2. Turn 1 on an external ad-hoc photo (outside `projects/`):
     - Executed via REAL `agy_cli` headless brain (inspecting 1024px canvas).
     - Runs tightened Pass 2 Visual Self-QC.
     - Writes all 3 files (`turn_XXX_before.jpg`, `turn_XXX_after.jpg`, `turn_XXX.json`)
       into `D:\\PhoToSop_AI_Studio\\projects\\_adhoc_qc_audit\\`.
  3. Turn 2 on the same ad-hoc photo (consecutive adjustment without layer lock):
     - Uses ad-hoc conversation memory (`history_turns_sent >= 2`).
     - Verifies ZERO duplicate global Adjustment Layers of the same `LayerKind` stacked
       on top of each other (in-place `~ SỬA` enforced system-wide).
     - Runs Pass 2 Visual Self-QC and writes all 3 files for Turn 2 into `_adhoc_qc_audit\\`.
  4. Cleans up temporary test photo, Photoshop tab, and test turn artifacts in `_adhoc_qc_audit\\`.
"""

from __future__ import annotations

import json
import shutil
import sys
import tempfile
from collections import Counter
from pathlib import Path
from typing import Dict, List

from PIL import Image, ImageDraw

ROOT = Path(__file__).resolve().parents[2]
if str(ROOT) not in sys.path:
    sys.path.insert(0, str(ROOT))

from ps_studio.brain_provider import BrainProvider  # noqa: E402
from ps_studio.design_planner import ADJUSTMENT_OP_TO_PS_KIND  # noqa: E402
from ps_studio.ps2024_bridge import PS2024Bridge  # noqa: E402
from ps_studio.studio_overlay_app import StudioOverlayAPI  # noqa: E402


def _make_external_photo(path: Path, width: int = 1080, height: int = 1080) -> Path:
    """Create a neutral high-dynamic-range test image outside `projects/`."""
    img = Image.new("RGB", (width, height), (36, 48, 66))
    draw = ImageDraw.Draw(img)
    for y in range(height):
        t = y / max(1, height - 1)
        r = int(34 + 120 * t)
        g = int(46 + 102 * t)
        b = int(68 + 70 * (1 - t))
        draw.line([(0, y), (width, y)], fill=(r, g, b))
    draw.ellipse([160, 140, 420, 400], fill=(235, 195, 140))
    draw.rounded_rectangle([320, 440, 760, 960], radius=64, fill=(62, 74, 92))
    draw.ellipse([430, 260, 650, 480], fill=(210, 170, 145))
    img.save(path, format="PNG")
    return path


def _count_global_adjustment_kinds(layers: List[Dict]) -> Counter:
    adj_kinds = set(ADJUSTMENT_OP_TO_PS_KIND.values())
    counts: Counter = Counter()
    for lyr in layers:
        kind = str(lyr.get("kind") or "")
        # Photoshop attaches a default white mask to all Adjustment Layers; exclude only clipped layers
        if kind in adj_kinds and not lyr.get("grouped"):
            counts[kind] += 1
    return counts


def main() -> int:
    print("=" * 74)
    print("V4.2.1 LIVE VERIFICATION — agy CLI PRO HEADLESS + ANTI-STACKING + AD-HOC QC")
    print("=" * 74)

    # ------------------------------------------------------------------
    # 1. Verify agy CLI & BrainProvider.probe_providers()
    # ------------------------------------------------------------------
    probe = BrainProvider(preferred_mode="auto").probe_providers()
    print(f"[Probe] active_provider={probe.get('active_provider')} | "
          f"agy_cli_available={probe.get('agy_cli_available')} | "
          f"agy_cli_version={probe.get('agy_cli_version')} | "
          f"agy_cli_path={probe.get('agy_cli_path')}")
    assert probe.get("agy_cli_available") is True, f"FAIL: agy CLI not detected: {probe}"
    assert probe.get("active_provider") == "agy_cli", f"FAIL: Expected agy_cli priority: {probe}"
    assert probe.get("agy_cli_version"), f"FAIL: Missing agy version: {probe}"
    print("[PASS 1/4] agy CLI installed & prioritized by BrainProvider OK")

    # ------------------------------------------------------------------
    # 2. Open External Ad-Hoc Photo in Photoshop 2024 (NO Managed Project)
    # ------------------------------------------------------------------
    bridge = PS2024Bridge(auto_launch=True)
    api = StudioOverlayAPI(workspace_root=ROOT, bridge=bridge, auto_launch_ps=True)

    tmp_dir = Path(tempfile.mkdtemp(prefix="ps_v421_adhoc_"))
    ext_photo = _make_external_photo(tmp_dir / "external_adhoc_sample.png")
    adhoc_qc_dir = ROOT / "projects" / "_adhoc_qc_audit"
    created_qc_files: List[Path] = []

    try:
        bridge.close_all_documents()
        bridge.open_document(ext_photo)
        st = api.get_status()
        assert st.get("project") is None, f"FAIL: Expected ad-hoc session (project=None), got {st.get('project')}"
        assert st.get("active_document"), f"FAIL: External photo did not open: {st}"
        print(f"          Opened ad-hoc external photo: {st.get('active_document')} (project=None)")

        # ------------------------------------------------------------------
        # Turn 1 on Ad-Hoc Photo (REAL agy_cli headless + Self-QC + _adhoc_qc_audit)
        # ------------------------------------------------------------------
        t1_prompt = "Chỉnh tương phản và nâng sáng nhẹ nhàng cho bức ảnh, giữ chi tiết vùng tối và vùng sáng tự nhiên"
        print(f"\n[Turn 1]  Prompt: {t1_prompt}")
        t1 = api.send_prompt(t1_prompt)
        print(f"          ok={t1.get('ok')} | mode={t1.get('mode')} | provider={t1.get('provider_used')}")
        print(f"          thinking_vi: {(t1.get('thinking_vi') or '')[:180]}")
        print(f"          layer_changes: {t1.get('layer_changes')}")
        print(f"          self_qc_verdict={t1.get('self_qc_verdict')} | elapsed={t1.get('elapsed_sec')}s")
        print(f"          qc_audit={t1.get('qc_audit')}")

        assert t1.get("ok"), f"FAIL: Turn 1 failed: {t1}"
        assert t1.get("mode") == "execute", f"FAIL: Expected execute mode on Turn 1, got {t1.get('mode')}"
        assert t1.get("provider_used") == "agy_cli", f"FAIL: Expected agy_cli provider, got {t1.get('provider_used')}"
        assert t1.get("self_qc_verdict") in ("PASS", "PASS_AFTER_RETRY"), (
            f"FAIL: Visual Self-QC did not complete cleanly on Turn 1: {t1.get('self_qc_verdict')} | {t1.get('self_qc_detail')}"
        )

        qc1 = t1.get("qc_audit") or {}
        assert qc1.get("scope") == "adhoc", f"FAIL: Expected adhoc scope, got {qc1}"
        assert Path(qc1["dir"]).resolve() == adhoc_qc_dir.resolve(), f"FAIL: Wrong ad-hoc qc dir: {qc1}"
        for k in ("before_jpg", "after_jpg", "json_path"):
            p = Path(qc1[k])
            assert p.exists() and p.stat().st_size > 0, f"FAIL: Missing/empty ad-hoc QC file {k}: {p}"
            created_qc_files.append(p)

        fp_t1 = bridge.get_layer_tree_fingerprint()
        adj_t1 = _count_global_adjustment_kinds(fp_t1.get("layers", []))
        print(f"          Global Adjustment Layer counts after Turn 1: {dict(adj_t1)}")
        print("[PASS 2/4] Ad-Hoc Turn 1 via agy_cli + Self-QC + _adhoc_qc_audit OK")

        # ------------------------------------------------------------------
        # Turn 2 on Same Ad-Hoc Photo (Anti-Stacking Check + Memory + Self-QC)
        # ------------------------------------------------------------------
        t2_prompt = "Điều chỉnh lại tương phản dịu hơn và tăng nhẹ độ ấm cho bức ảnh, tránh bết vùng tối"
        print(f"\n[Turn 2]  Prompt: {t2_prompt}")
        t2 = api.send_prompt(t2_prompt)
        print(f"          ok={t2.get('ok')} | mode={t2.get('mode')} | provider={t2.get('provider_used')} | history_turns_sent={t2.get('history_turns_sent')}")
        print(f"          thinking_vi: {(t2.get('thinking_vi') or '')[:180]}")
        print(f"          layer_changes: {t2.get('layer_changes')}")
        print(f"          self_qc_verdict={t2.get('self_qc_verdict')} | elapsed={t2.get('elapsed_sec')}s")
        print(f"          qc_audit={t2.get('qc_audit')}")

        assert t2.get("ok"), f"FAIL: Turn 2 failed: {t2}"
        assert t2.get("mode") == "execute", f"FAIL: Expected execute mode on Turn 2, got {t2.get('mode')}"
        assert t2.get("provider_used") == "agy_cli", f"FAIL: Expected agy_cli provider, got {t2.get('provider_used')}"
        assert int(t2.get("history_turns_sent", 0)) >= 2, (
            f"FAIL: Ad-hoc history not injected on Turn 2: {t2.get('history_turns_sent')}"
        )
        assert t2.get("self_qc_verdict") in ("PASS", "PASS_AFTER_RETRY"), (
            f"FAIL: Visual Self-QC did not complete cleanly on Turn 2: {t2.get('self_qc_verdict')}"
        )

        fp_t2 = bridge.get_layer_tree_fingerprint()
        adj_t2 = _count_global_adjustment_kinds(fp_t2.get("layers", []))
        print(f"          Global Adjustment Layer counts after Turn 2: {dict(adj_t2)}")
        duplicates = {k: v for k, v in adj_t2.items() if v > 1}
        assert not duplicates, f"FAIL: Duplicate global Adjustment Layers stacked on Turn 2! {duplicates}"

        qc2 = t2.get("qc_audit") or {}
        assert qc2.get("scope") == "adhoc", f"FAIL: Expected adhoc scope on Turn 2, got {qc2}"
        for k in ("before_jpg", "after_jpg", "json_path"):
            p = Path(qc2[k])
            assert p.exists() and p.stat().st_size > 0, f"FAIL: Missing/empty Turn 2 ad-hoc QC file {k}: {p}"
            created_qc_files.append(p)
        qc2_json = json.loads(Path(qc2["json_path"]).read_text(encoding="utf-8"))
        assert qc2_json.get("scope") == "adhoc" and int(qc2_json.get("history_turns_sent", 0)) >= 2
        print("[PASS 3/4] Ad-Hoc Turn 2 Anti-Stacking (0 duplicates) + Memory + Self-QC + _adhoc_qc_audit OK")

    finally:
        # ------------------------------------------------------------------
        # 4. Clean up temporary test artifacts
        # ------------------------------------------------------------------
        try:
            bridge.close_all_documents()
        except Exception:
            pass
        for f in created_qc_files:
            try:
                if f.exists():
                    f.unlink()
            except Exception:
                pass
        if adhoc_qc_dir.exists() and not any(adhoc_qc_dir.iterdir()):
            try:
                adhoc_qc_dir.rmdir()
            except Exception:
                pass
        shutil.rmtree(tmp_dir, ignore_errors=True)

    assert not any(f.exists() for f in created_qc_files), "FAIL: Some temporary ad-hoc QC test files remain!"
    print("[PASS 4/4] Temporary test files & Photoshop tab cleaned up cleanly OK")
    print("=" * 74)
    print("ALL 4/4 V4.2.1 LIVE VERIFICATION TESTS PASSED!")
    print("=" * 74)
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
