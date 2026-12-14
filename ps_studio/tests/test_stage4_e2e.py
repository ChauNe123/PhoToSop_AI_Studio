"""Stage 4 End-to-End Acceptance Suite — Final Handover Verification.

Verifies every QC Gatekeeper criterion for Stage 4:
1. `photoshop_mcp_server.py`: import, MCP JSON-RPC 2.0 `initialize`, `tools/list` (>=12 tools),
   `tools/call` (`ps_brand_list` seeing `safe_drive`), plus real stdio pipe subprocess test.
2. Workspace Hygiene & READ-ONLY Integrity:
   - Legacy V3 code archived safely in `_archive_v3_photocraft/`
   - Temporary QA projects/brands removed cleanly; `brands/safe_drive/` seeded
   - All 5 READ-ONLY roots intact (`knowledge/courses`, `knowledge/skills`, `knowledge/brands`, `models`, `.venv_onnx`)
3. `PhoToSop_AI_Studio.exe` PE Header Audit: confirms `IMAGE_SUBSYSTEM_WINDOWS_GUI` (0 CMD window).
4. Live Lifecycle E2E of `PhoToSop_AI_Studio.exe`:
   - Starts Adobe Photoshop 2024 Local + `pythonw.exe` AI Overlay together
   - Single-instance Mutex rejects duplicate launch cleanly
   - Closing Photoshop 2024 shuts down `pythonw.exe` Overlay + Launcher cleanly (0 orphan processes)
   - `projects/_launcher.log` contains 0 `[ERROR]` lines and complete lifecycle logs.
"""

from __future__ import annotations

import json
import subprocess
import sys
import time
from pathlib import Path
from typing import List

import pefile

WORKSPACE_ROOT = Path(r"D:\PhoToSop_AI_Studio")
if str(WORKSPACE_ROOT) not in sys.path:
    sys.path.insert(0, str(WORKSPACE_ROOT))

from ps_studio.photoshop_mcp_server import PhotoshopMCPServer, list_mcp_tools


def _ps_json(ps_script: str) -> str:
    res = subprocess.run(
        ["powershell", "-NoProfile", "-Command", ps_script],
        capture_output=True,
        text=True,
        encoding="utf-8",
        errors="replace",
        check=False,
        creationflags=getattr(subprocess, "CREATE_NO_WINDOW", 0),
    )
    return (res.stdout or "").strip()


def _get_overlay_pythonw_pids() -> List[int]:
    out = _ps_json(
        "Get-CimInstance Win32_Process -Filter \"Name='pythonw.exe'\" "
        "| Where-Object { $_.CommandLine -match 'ps_studio\\.studio_overlay_app' } "
        "| ForEach-Object { $_.ProcessId }"
    )
    return [int(line.strip()) for line in out.splitlines() if line.strip().isdigit()]


def _get_launcher_pids() -> List[int]:
    out = _ps_json(
        "Get-Process -Name 'PhoToSop_AI_Studio' -ErrorAction SilentlyContinue "
        "| ForEach-Object { $_.Id }"
    )
    return [int(line.strip()) for line in out.splitlines() if line.strip().isdigit()]


def _get_visible_photoshop_pids() -> List[int]:
    out = _ps_json(
        "Get-Process -Name 'Photoshop' -ErrorAction SilentlyContinue "
        "| Where-Object { $_.MainWindowHandle -ne 0 } "
        "| ForEach-Object { $_.Id }"
    )
    return [int(line.strip()) for line in out.splitlines() if line.strip().isdigit()]


def run_stage4_e2e_tests() -> None:
    report = {"tests": [], "passed": 0, "failed": 0}

    def record(name: str, ok: bool, detail: str = "") -> None:
        status = "PASS" if ok else "FAIL"
        print(f"[{status}] {name}" + (f" — {detail}" if detail else ""))
        report["tests"].append({"name": name, "ok": ok, "detail": detail})
        if ok:
            report["passed"] += 1
        else:
            report["failed"] += 1
            raise AssertionError(f"Test failed: {name} — {detail}")

    exe_path = WORKSPACE_ROOT / "PhoToSop_AI_Studio.exe"
    log_path = WORKSPACE_ROOT / "projects" / "_launcher.log"

    # ------------------------------------------------------------------
    # TEST 1: photoshop_mcp_server.py (Direct Dispatch + Live stdio Pipe)
    # ------------------------------------------------------------------
    server = PhotoshopMCPServer(WORKSPACE_ROOT)
    tools = list_mcp_tools()
    tool_names = {t["name"] for t in tools}
    r_init = server.handle_request({"jsonrpc": "2.0", "id": 1, "method": "initialize", "params": {}})
    r_list = server.handle_request({"jsonrpc": "2.0", "id": 2, "method": "tools/list", "params": {}})
    r_brands = server.handle_request(
        {"jsonrpc": "2.0", "id": 3, "method": "tools/call", "params": {"name": "ps_brand_list", "arguments": {}}}
    )
    brand_payload = json.loads(r_brands["result"]["content"][0]["text"])
    has_safe_drive = any(b["brand_slug"] == "safe_drive" for b in brand_payload.get("brands", []))

    # Real stdio pipe subprocess handshake
    stdio_in = (
        json.dumps({"jsonrpc": "2.0", "id": 10, "method": "initialize", "params": {}}) + "\n"
        + json.dumps({"jsonrpc": "2.0", "id": 11, "method": "tools/list", "params": {}}) + "\n"
    )
    proc = subprocess.run(
        [sys.executable, "-m", "ps_studio.photoshop_mcp_server"],
        input=stdio_in,
        capture_output=True,
        text=True,
        encoding="utf-8",
        cwd=str(WORKSPACE_ROOT),
        timeout=15,
        creationflags=getattr(subprocess, "CREATE_NO_WINDOW", 0),
    )
    stdio_lines = [json.loads(l) for l in proc.stdout.splitlines() if l.strip()]
    stdio_ok = (
        proc.returncode == 0
        and len(stdio_lines) == 2
        and stdio_lines[0]["id"] == 10
        and len(stdio_lines[1]["result"]["tools"]) >= 12
    )
    record(
        "1. photoshop_mcp_server.py Direct & stdio JSON-RPC 2.0 Verification",
        (
            len(tools) >= 12
            and {"ps_get_state", "ps_place_smart_object", "ps_execute_batch", "ps_tutorial_highlight"}.issubset(tool_names)
            and r_init["result"]["protocolVersion"] == "2024-11-05"
            and len(r_list["result"]["tools"]) == len(tools)
            and not r_brands["result"]["isError"]
            and has_safe_drive
            and stdio_ok
        ),
        f"tools={len(tools)}, safe_drive_visible={has_safe_drive}, stdio_handshake_ok={stdio_ok}",
    )

    # ------------------------------------------------------------------
    # TEST 2: Workspace Hygiene, V3 Archive & READ-ONLY Integrity Audit
    # ------------------------------------------------------------------
    archive_dir = WORKSPACE_ROOT / "_archive_v3_photocraft"
    readonly_dirs = [
        WORKSPACE_ROOT / "knowledge" / "courses",
        WORKSPACE_ROOT / "knowledge" / "skills",
        WORKSPACE_ROOT / "knowledge" / "brands",
        WORKSPACE_ROOT / "models",
        WORKSPACE_ROOT / ".venv_onnx",
    ]
    leftover_qa_projects = [
        p.name for p in (WORKSPACE_ROOT / "projects").iterdir()
        if p.is_dir() and ("Stage1_Live_QA" in p.name or "Stage2_Live_QA" in p.name or "Stage3_Live_QA" in p.name)
    ]
    leftover_qa_brands = [
        p.name for p in (WORKSPACE_ROOT / "brands").iterdir()
        if p.is_dir() and p.name in ("stage1_qa_brand", "novatech_stage2_qa")
    ]
    safe_drive_dir = WORKSPACE_ROOT / "brands" / "safe_drive"
    record(
        "2. Workspace Hygiene, Archive V3 & READ-ONLY Integrity",
        (
            (archive_dir / "agent_photocraft").exists()
            and not (WORKSPACE_ROOT / "agent_photocraft").exists()
            and all(d.exists() for d in readonly_dirs)
            and len(leftover_qa_projects) == 0
            and len(leftover_qa_brands) == 0
            and (safe_drive_dir / "brand_profile.json").exists()
            and (safe_drive_dir / "reference_guideline.jpg").exists()
        ),
        f"archived_v3=True, qa_projects={len(leftover_qa_projects)}, qa_brands={len(leftover_qa_brands)}, safe_drive_seeded=True",
    )

    # ------------------------------------------------------------------
    # TEST 3: PhoToSop_AI_Studio.exe Native WinExe PE Header Audit (0 CMD Window)
    # ------------------------------------------------------------------
    pe = pefile.PE(str(exe_path))
    subsystem = int(pe.OPTIONAL_HEADER.Subsystem)
    pe.close()
    exe_kb = round(exe_path.stat().st_size / 1024.0, 1)
    record(
        "3. PhoToSop_AI_Studio.exe WinExe PE Subsystem Audit (0 CMD Window)",
        exe_path.exists() and subsystem == 2,  # 2 == IMAGE_SUBSYSTEM_WINDOWS_GUI
        f"size={exe_kb}KB, PE_subsystem={subsystem} (IMAGE_SUBSYSTEM_WINDOWS_GUI)",
    )

    # ------------------------------------------------------------------
    # TEST 4: Full Live Lifecycle Test of PhoToSop_AI_Studio.exe
    # ------------------------------------------------------------------
    # Clean slate before testing launcher lifecycle
    _ps_json(
        "Stop-Process -Name 'PhoToSop_AI_Studio','Photoshop' -Force -ErrorAction SilentlyContinue; "
        "Get-CimInstance Win32_Process -Filter \"Name='pythonw.exe'\" "
        "| Where-Object { $_.CommandLine -match 'ps_studio\\.studio_overlay_app' } "
        "| ForEach-Object { Stop-Process -Id $_.ProcessId -Force -ErrorAction SilentlyContinue }"
    )
    time.sleep(2.0)
    if log_path.exists():
        log_path.unlink()

    launcher_proc = subprocess.Popen([str(exe_path)], cwd=str(WORKSPACE_ROOT))
    try:
        # Wait up to 70s for both Adobe Photoshop 2024 visible window AND pythonw.exe Overlay
        deadline = time.time() + 70.0
        ps_pids: List[int] = []
        ov_pids: List[int] = []
        while time.time() < deadline:
            ps_pids = _get_visible_photoshop_pids()
            ov_pids = _get_overlay_pythonw_pids()
            if ps_pids and ov_pids:
                break
            time.sleep(1.0)

        both_up = bool(ps_pids) and bool(ov_pids)
        time.sleep(2.0)

        # Verify Single-Instance Mutex blocks duplicate launch cleanly
        dup_proc = subprocess.run([str(exe_path)], cwd=str(WORKSPACE_ROOT), timeout=6)
        ov_pids_after_dup = _get_overlay_pythonw_pids()
        mutex_ok = (dup_proc.returncode == 0) and (len(ov_pids_after_dup) == 1)

        # Simulate user closing Adobe Photoshop 2024 -> Launcher must terminate Overlay cleanly
        _ps_json("Stop-Process -Name 'Photoshop' -Force -ErrorAction SilentlyContinue")

        shutdown_deadline = time.time() + 12.0
        rem_ov: List[int] = [1]
        rem_launcher: List[int] = [1]
        while time.time() < shutdown_deadline:
            rem_ov = _get_overlay_pythonw_pids()
            rem_launcher = _get_launcher_pids()
            if not rem_ov and not rem_launcher:
                break
            time.sleep(0.5)

        log_text = log_path.read_text(encoding="utf-8") if log_path.exists() else ""
        error_lines = [l for l in log_text.splitlines() if "[ERROR]" in l]
        clean_log_ok = (
            len(error_lines) == 0
            and "Launcher Started" in log_text
            and "AI Overlay launched cleanly" in log_text
            and "Duplicate launch prevented by Mutex" in log_text
            and "Launcher Exited Cleanly" in log_text
        )

        record(
            "4. Live Lifecycle of PhoToSop_AI_Studio.exe (Start -> Mutex -> Close PS -> 0 Orphans -> Log 0 Error)",
            both_up and mutex_ok and len(rem_ov) == 0 and len(rem_launcher) == 0 and clean_log_ok,
            f"ps_pids={ps_pids}, overlay_pids={ov_pids}, mutex_ok={mutex_ok}, orphan_pythonw={len(rem_ov)}, orphan_launcher={len(rem_launcher)}, log_errors={len(error_lines)}",
        )

        print("\n--- projects/_launcher.log ---")
        print(log_text.strip())
        print("\n" + "=" * 78)
        print(f"STAGE 4 E2E ACCEPTANCE COMPLETE: {report['passed']}/{report['passed'] + report['failed']} PASSED")
        print("=" * 78)
    finally:
        if launcher_proc.poll() is None:
            launcher_proc.kill()
        _ps_json(
            "Stop-Process -Name 'PhoToSop_AI_Studio','Photoshop' -Force -ErrorAction SilentlyContinue; "
            "Get-CimInstance Win32_Process -Filter \"Name='pythonw.exe'\" "
            "| Where-Object { $_.CommandLine -match 'ps_studio\\.studio_overlay_app' } "
            "| ForEach-Object { Stop-Process -Id $_.ProcessId -Force -ErrorAction SilentlyContinue }"
        )


if __name__ == "__main__":
    run_stage4_e2e_tests()
