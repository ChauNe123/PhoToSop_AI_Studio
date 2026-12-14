"""Live Verification Suite: Chat Session Reset (`new_chat`), Per-Tab Isolation & Strict Adherence.

Verifies on live Adobe Photoshop 2024:
  (a) `api.new_chat()` clears `recent_history` fed to AI (writing a session-cut marker)
      while preserving 100% of PSD files, Photoshop Layers, and Project Snapshots.
  (b) Switching between open Photoshop Document/Tabs automatically isolates `recent_history`
      and `active_doc_key` so chat context from Tab A NEVER leaks into Tab B.
  (c) 6 Iron Rules & Zero-Clutter UI Audit (`0` sliders, `0` examples, `Chat mới` button,
      Anti-PyWebView-Recursion, Strict Prompt Adherence & `remove_regions` rules present).
"""

from __future__ import annotations

import shutil
import sys
import tempfile
from pathlib import Path

from PIL import Image

ROOT = Path(__file__).resolve().parents[2]
if str(ROOT) not in sys.path:
    sys.path.insert(0, str(ROOT))

from ps_studio.design_planner import DesignPlanner, V42_SYSTEM_PROMPT  # noqa: E402
from ps_studio.ps2024_bridge import PS2024Bridge  # noqa: E402
from ps_studio.studio_overlay_app import StudioOverlayAPI, UI_HTML_PATH  # noqa: E402


def main() -> int:
    print("=" * 72)
    print("CHAT ISOLATION, `new_chat()` & STRICT ADHERENCE VERIFICATION")
    print("=" * 72)

    # ------------------------------------------------------------------
    # 1. Static Audit: 6 Iron Rules, Zero-Clutter UI, Strict Adherence
    # ------------------------------------------------------------------
    html = UI_HTML_PATH.read_text(encoding="utf-8")
    assert 'type="range"' not in html, "FAIL: Found banned slider type='range'"
    assert "VD:" not in html and "Ví dụ" not in html, "FAIL: Found banned example text"
    assert 'placeholder="Nhập yêu cầu..."' in html, "FAIL: Placeholder mismatch"
    assert "startNewChat()" in html and "Chat mới" in html, "FAIL: Missing 'Chat mới' button in UI"
    assert "syncActiveDocKey" in html, "FAIL: Missing active_doc_key tab-switch sync in UI"

    assert "STRICT PROMPT ADHERENCE" in V42_SYSTEM_PROMPT, "FAIL: Missing Strict Prompt Adherence rule"
    assert "remove_regions" in V42_SYSTEM_PROMPT, "FAIL: Missing remove_regions guidance"
    print("[PASS 1/4] 6 Iron Rules, Zero-Clutter UI ('Chat mới') & Strict Prompt Adherence Audit OK")

    bridge = PS2024Bridge(auto_launch=True)
    api = StudioOverlayAPI(workspace_root=ROOT, bridge=bridge, auto_launch_ps=True)

    # Anti-PyWebView-Recursion check
    public_non_callables = [k for k in dir(api) if not k.startswith("_") and not callable(getattr(api, k))]
    assert not public_non_callables, f"FAIL: Public non-callable attrs: {public_non_callables}"
    assert callable(getattr(api, "new_chat", None)), "FAIL: api.new_chat missing"

    tmp_dir = Path(tempfile.mkdtemp(prefix="ps_chat_iso_"))
    tab_a = tmp_dir / "tab_alpha.png"
    tab_b = tmp_dir / "tab_beta.png"
    Image.new("RGB", (640, 480), (40, 90, 150)).save(tab_a)
    Image.new("RGB", (640, 480), (160, 110, 60)).save(tab_b)

    project_dir: Path | None = None
    try:
        bridge.close_all_documents()

        # ------------------------------------------------------------------
        # 2. (a) Managed Project: `new_chat()` clears `recent_history` but keeps PSD, Layers & Snapshots
        # ------------------------------------------------------------------
        created = api.create_project(name="Chat_Isolation_QA", preset="square")
        assert created.get("ok"), f"FAIL: create_project failed: {created}"
        project_dir = Path(created["project"]["project_dir"])
        meta_before = api._workspace.load_meta(project_dir)
        psd_path = project_dir / meta_before.psd_file
        assert psd_path.exists(), f"FAIL: PSD missing: {psd_path}"
        snaps_before = list(meta_before.snapshots)
        assert len(snaps_before) >= 1, "FAIL: Expected initial snapshot v00"

        # Add a test layer and record 2 chat turns into project's chat_history.json
        bridge.create_solid_color_fill("#123456", name="Keep_Me_After_NewChat")
        fp_before_reset = bridge.get_layer_tree_fingerprint()
        layer_count_before = len(fp_before_reset["layers"])

        info_proj = bridge.get_app_info()
        proj_doc_key = DesignPlanner.resolve_doc_session_key(project_dir, info_proj)
        api._workspace.append_chat_message(project_dir, role="user", content="Lệnh cũ 1", extra={"doc_key": proj_doc_key})
        api._workspace.append_chat_message(project_dir, role="assistant", content="Đã xong lệnh cũ 1", extra={"doc_key": proj_doc_key})

        hist_before = api._planner._load_recent_conversation(project_dir, doc_key=proj_doc_key)
        assert len(hist_before) == 2, f"FAIL: Expected 2 messages before new_chat, got {hist_before}"

        # Click "Chat mới" (`api.new_chat()`)
        reset_res = api.new_chat()
        print(f"          new_chat() on project: {reset_res}")
        assert reset_res.get("ok") and reset_res.get("marker_written") is True

        hist_after = api._planner._load_recent_conversation(project_dir, doc_key=proj_doc_key)
        assert hist_after == [], f"FAIL: recent_history NOT cleared after new_chat(): {hist_after}"

        # Verify PSD, Layers, and Snapshots are 100% preserved!
        meta_after = api._workspace.load_meta(project_dir)
        fp_after_reset = bridge.get_layer_tree_fingerprint()
        assert psd_path.exists(), "FAIL: PSD deleted by new_chat!"
        assert len(meta_after.snapshots) == len(snaps_before), "FAIL: Snapshots modified by new_chat!"
        assert len(fp_after_reset["layers"]) == layer_count_before, "FAIL: Photoshop layers modified by new_chat!"
        assert any(l.get("name") == "Keep_Me_After_NewChat" for l in fp_after_reset["layers"])
        print("[PASS 2/4] `new_chat()` cleared recent_history cleanly while preserving PSD, Layers & Snapshots OK")

        # ------------------------------------------------------------------
        # 3. (b) Switching Photoshop Document Tabs automatically isolates chat history
        # ------------------------------------------------------------------
        bridge.open_document(tab_a)
        st_a = api.get_status()
        doc_key_a = st_a.get("active_doc_key")
        assert st_a.get("project") is None, f"FAIL: External tab_alpha should detach project, got {st_a.get('project')}"
        assert doc_key_a and "tab_alpha.png" in doc_key_a, f"FAIL: Unexpected doc_key_a: {doc_key_a}"

        api._planner._append_ad_hoc_memory(doc_key_a, "user", "Chỉnh màu ấm riêng cho ảnh Alpha")
        api._planner._append_ad_hoc_memory(doc_key_a, "assistant", "Đã chỉnh ấm ảnh Alpha")
        assert len(api._planner._load_recent_conversation(None, doc_key=doc_key_a)) == 2

        # Open & switch to Tab B (`tab_beta.png`)
        bridge.open_document(tab_b)
        st_b = api.get_status()
        doc_key_b = st_b.get("active_doc_key")
        assert doc_key_b and "tab_beta.png" in doc_key_b and doc_key_b != doc_key_a
        hist_b = api._planner._load_recent_conversation(None, doc_key=doc_key_b)
        assert hist_b == [], f"FAIL: Tab A history leaked into Tab B! {hist_b}"

        api._planner._append_ad_hoc_memory(doc_key_b, "user", "Xóa xe thừa trên ảnh Beta")
        assert len(api._planner._load_recent_conversation(None, doc_key=doc_key_b)) == 1
        assert len(api._planner._load_recent_conversation(None, doc_key=doc_key_a)) == 2

        # Click new_chat() on Tab B -> clears ONLY Tab B, Tab A stays intact
        reset_b = api.new_chat()
        assert reset_b.get("ok") and reset_b.get("doc_key") == doc_key_b
        assert api._planner._load_recent_conversation(None, doc_key=doc_key_b) == []
        assert len(api._planner._load_recent_conversation(None, doc_key=doc_key_a)) == 2

        # Switch back to Tab A in Photoshop -> status reflects Tab A cleanly
        bridge.switch_document("tab_alpha.png")
        st_back_a = api.get_status()
        assert st_back_a.get("active_doc_key") == doc_key_a
        print(f"          Isolated keys verified: Tab A={doc_key_a} | Tab B={doc_key_b}")
        print("[PASS 3/4] Automatic Per-Document/Tab Chat Memory Isolation on Photoshop 2024 OK")

    finally:
        if project_dir and project_dir.exists():
            try:
                api.delete_project(str(project_dir))
            except Exception:
                pass
        try:
            bridge.close_all_documents()
        except Exception:
            pass
        shutil.rmtree(tmp_dir, ignore_errors=True)

    leftover = [p.name for p in (ROOT / "projects").iterdir() if p.is_dir() and "Chat_Isolation_QA" in p.name]
    assert not leftover, f"FAIL: Leftover test project: {leftover}"
    print("[PASS 4/4] Clean up temporary test project & Photoshop tabs OK")
    print("=" * 72)
    print("ALL 4/4 CHAT ISOLATION & STRICT ADHERENCE TESTS PASSED!")
    print("=" * 72)
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
