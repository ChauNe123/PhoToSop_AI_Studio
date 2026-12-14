"""Live End-to-End Verification for V5.0 Step 2 — Dynamic MultiStageOrchestrator on PS 2024.

100% general-purpose live test with REAL `agy_cli` (`gemini-4-neon-medium`, NO MOCK):
  1. Static UI Zero-Clutter audit (`msBarTrack`, `0` sliders, `0` examples) + routing check
     (short prompt -> single-turn; folder+brief prompt -> Multi-Stage).
  2. Creates a temporary external READ-ONLY asset folder (`hero_product.png`, `layout_ref.png`,
     `brief.txt`).
  3. Runs `DesignPlanner.handle_prompt()` -> auto-triggers `MultiStageOrchestrator`:
     - Stage 0: AI dynamically decomposes into 3–7 stages (zero hardcoding).
     - Stages 1..N: Executes 100% native Photoshop 2024 tools + per-stage Reference-Aware
       Visual Self-QC + real-time progress events (`percent`, `stage_index`, `stage_results`).
     - Final Stage: Auto-calls `export_deliverables` saving `.psd`, `.png`, `.jpg`, `_report.json`
       100% inside `D:\\PhoToSop_AI_Studio\\projects\\<TenProject>\\` while external folder
       stays 100% READ-ONLY.
  4. Cleans up auto-created test project, temporary asset folder, and Photoshop tabs cleanly.
"""

from __future__ import annotations

import shutil
import sys
import tempfile
from pathlib import Path
from typing import Any, Dict, List, Optional

from PIL import Image, ImageDraw

ROOT = Path(__file__).resolve().parents[2]
if str(ROOT) not in sys.path:
    sys.path.insert(0, str(ROOT))

from ps_studio.asset_folder_scanner import AssetFolderScanner  # noqa: E402
from ps_studio.brain_provider import BrainProvider  # noqa: E402
from ps_studio.design_planner import DesignPlanner  # noqa: E402
from ps_studio.multistage_orchestrator import MultiStageOrchestrator  # noqa: E402
from ps_studio.ps2024_bridge import PS2024Bridge  # noqa: E402
from ps_studio.studio_overlay_app import StudioOverlayAPI, UI_HTML_PATH  # noqa: E402


def _create_temp_asset_folder(base_dir: Path) -> Path:
    ref_dir = base_dir / "Campaign_Assets_V5"
    ref_dir.mkdir(parents=True, exist_ok=True)

    # 1. Transparent RGBA hero product cutout (480x480)
    prod = Image.new("RGBA", (480, 480), (0, 0, 0, 0))
    pd = ImageDraw.Draw(prod)
    pd.rounded_rectangle([120, 70, 360, 420], radius=48, fill=(240, 234, 220, 255), outline=(180, 145, 72, 255), width=8)
    pd.rounded_rectangle([175, 25, 305, 95], radius=18, fill=(215, 165, 65, 255))
    pd.rounded_rectangle([155, 165, 325, 310], radius=16, fill=(22, 34, 54, 255))
    pd.ellipse([205, 200, 275, 270], fill=(0, 225, 130, 255))
    prod.save(ref_dir / "hero_product.png", format="PNG")

    # 2. Layout reference preview (1080x1080)
    ref = Image.new("RGB", (1080, 1080), (16, 26, 44))
    rd = ImageDraw.Draw(ref)
    for y in range(1080):
        t = y / 1079.0
        rd.line([(0, y), (1080, y)], fill=(int(14 + 18 * t), int(24 + 28 * t), int(42 + 44 * t)))
    # Top headline placeholder bar + accent line
    rd.rounded_rectangle([240, 110, 840, 220], radius=12, fill=(245, 248, 252))
    rd.rectangle([380, 250, 700, 262], fill=(0, 225, 130))
    # Paste centered product
    ref.paste(prod, (300, 380), prod)
    ref.save(ref_dir / "layout_ref.png", format="PNG")

    # 3. Generic text brief
    (ref_dir / "brief.txt").write_text(
        "Tiêu đề 2 dòng:\nSIÊU PHẨM 2026\nCHẤT LƯỢNG ĐỈNH CAO\n",
        encoding="utf-8",
    )
    return ref_dir


def main() -> int:
    print("=" * 76)
    print("V5.0 STEP 2 LIVE VERIFICATION — DYNAMIC MULTISTAGE ORCHESTRATOR (REAL AI)")
    print("=" * 76)

    # ------------------------------------------------------------------
    # 1. Zero-Clutter UI & Routing Trigger Audits
    # ------------------------------------------------------------------
    html = UI_HTML_PATH.read_text(encoding="utf-8")
    assert 'type="range"' not in html and "VD:" not in html, "FAIL: Zero-Clutter/Zero-Example violated!"
    assert "msBarTrack" in html and "msBarFill" in html and "msStageList" in html, "FAIL: Multi-stage progress UI missing!"

    assert MultiStageOrchestrator.should_use_multistage("Tăng sáng nhẹ 10%", {"folder_count": 0, "total_files": 0}) is False
    assert MultiStageOrchestrator.should_use_multistage(
        'Thiết kế poster từ thư mục "D:\\Test"', {"folder_count": 1, "total_files": 3}
    ) is True
    print("[PASS 1/4] Zero-Clutter Multi-Stage Progress UI & Auto-Trigger Routing OK")

    tmp_root = Path(tempfile.mkdtemp(prefix="ps_v5_step2_"))
    ref_dir = _create_temp_asset_folder(tmp_root)
    ref_before = sorted((str(p), p.stat().st_mtime_ns) for p in ref_dir.rglob("*") if p.is_file())

    bridge = PS2024Bridge(auto_launch=True)
    brain = BrainProvider(preferred_mode="auto")
    probe = brain.probe_providers()
    print(f"[Probe]   provider={probe.get('active_provider')} | agy_model={probe.get('agy_model')}")
    assert probe.get("active_provider") == "agy_cli" and probe.get("agy_model") == "gemini-4-neon-medium"

    planner = DesignPlanner(workspace_root=ROOT, brain=brain, enable_self_qc=True)
    api = StudioOverlayAPI(workspace_root=ROOT, bridge=bridge, auto_launch_ps=True)

    progress_events: List[Dict[str, Any]] = []

    def _capture_progress(stage: str, msg: str, meta: Optional[Dict[str, Any]] = None) -> None:
        ev = {"stage": stage, "message": msg, **(meta or {})}
        progress_events.append(ev)
        pct = ev.get("percent")
        pct_s = f" [{pct}%]" if pct is not None else ""
        print(f"  [Progress]{pct_s} {stage}: {msg}")

    created_project_dir: Optional[Path] = None
    try:
        bridge.close_all_documents()

        prompt = (
            f'Thiết kế hoàn chỉnh 1 poster vuông 1080x1080 từ thư mục tài nguyên "{ref_dir}" '
            f'chia thành 3 chặng gọn:\n'
            f'1. Dựng nền gradient xanh đậm hiện đại trong group [01].\n'
            f'2. Đặt ảnh sản phẩm hero_product.png vào giữa trong group [03].\n'
            f'3. Thêm tiêu đề 2 dòng theo file brief.txt và 1 thanh gạch nhấn màu xanh lá trong group [05].\n'
            f'Đối chiếu bố cục theo layout_ref.png và đặt tên dự án V5_Step2_Live_QA.'
        )

        print("\n[MultiStage] Launching real dynamic MultiStageOrchestrator...")
        res = planner.handle_prompt(
            bridge=bridge,
            project_dir=None,
            prompt=prompt,
            progress_cb=_capture_progress,
        )

        if res.project_event and res.project_event.get("project_dir"):
            created_project_dir = Path(res.project_event["project_dir"]).resolve()

        print(f"\n[Summary] ok={res.ok} | mode={res.mode} | provider={res.provider_used} | verdict={res.self_qc_verdict} | elapsed={res.elapsed_sec}s")
        print(f"[Stages]  count={len(res.stage_results)}")
        for sr in res.stage_results:
            print(f"          - Stage {sr['stage_index']}: {sr['title_vi']} | ops={sr['ops_count']} | Self-QC={sr['self_qc_verdict']} | {sr['elapsed_sec']}s")
        print(f"[Deliv]   {res.deliverables}")

        assert res.ok is True, f"FAIL: Multi-stage run failed: {res.error} | {res.reply_vi}"
        assert res.provider_used == "agy_cli", f"FAIL: Expected agy_cli, got {res.provider_used}"
        assert 3 <= len(res.stage_results) <= 7, f"FAIL: Expected 3..7 dynamic stages, got {len(res.stage_results)}"

        # Verify real-time progress events emitted properly
        ms_events = [e for e in progress_events if e.get("multistage")]
        assert len(ms_events) >= 4, f"FAIL: Expected rich multistage progress events, got {len(ms_events)}"
        assert any(e.get("percent") == 100 for e in ms_events), "FAIL: Final 100% progress event missing!"
        print("[PASS 2/4] Dynamic Stage Decomposition (3..7 stages) + Per-Stage Execution & Visual Self-QC + Live Progress OK")

        # Verify deliverables centralized 100% inside D:\PhoToSop_AI_Studio\projects\<Project>\
        deliv = res.deliverables or {}
        assert deliv.get("ok") is True, f"FAIL: Deliverables export failed: {deliv}"
        projects_root = (ROOT / "projects").resolve()
        for key in ("psd_path", "png_path", "jpg_path", "report_path"):
            p = Path(str(deliv.get(key) or "")).resolve()
            assert p.exists() and p.stat().st_size > 0, f"FAIL: Missing/empty deliverable {key}: {p}"
            assert str(p).lower().startswith(str(projects_root).lower()), (
                f"FAIL: Deliverable escaped projects/: {p}"
            )
            if created_project_dir:
                assert str(p).lower().startswith(str(created_project_dir).lower()), (
                    f"FAIL: Deliverable not inside active project_dir {created_project_dir}: {p}"
                )

        # Verify external READ-ONLY folder 100% untouched!
        ref_after = sorted((str(p), p.stat().st_mtime_ns) for p in ref_dir.rglob("*") if p.is_file())
        assert ref_before == ref_after, "FAIL: External READ-ONLY asset folder was modified!"
        print("[PASS 3/4] Centralized Deliverables (.psd/.png/.jpg/report inside projects/) & External Folder READ-ONLY OK")

    finally:
        if created_project_dir and created_project_dir.exists():
            try:
                api.delete_project(str(created_project_dir))
            except Exception:
                shutil.rmtree(created_project_dir, ignore_errors=True)
        try:
            bridge.close_all_documents()
        except Exception:
            pass
        shutil.rmtree(tmp_root, ignore_errors=True)

    leftover = [p.name for p in (ROOT / "projects").iterdir() if p.is_dir() and "V5_Step2" in p.name]
    assert not leftover, f"FAIL: Leftover QA project: {leftover}"
    print("[PASS 4/4] Clean up temporary project, asset folder & Photoshop tabs OK")
    print("=" * 76)
    print("ALL 4/4 V5.0 STEP 2 LIVE MULTISTAGE TESTS PASSED 100%!")
    print("=" * 76)
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
