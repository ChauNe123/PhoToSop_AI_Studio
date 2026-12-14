"""Lightweight Local MCP Server (stdio JSON-RPC 2.0) for Adobe Photoshop 2024.

Allows Antigravity App (e.g. when using `image-generator` for complex 3D assets
or bespoke illustrations) to inspect the live Photoshop 2024 canvas and pump
Smart Objects, Adjustment Layers, Vietnamese Typography, or Tutorial Highlights
straight into the active Photoshop 2024 document with 1-step `suspendHistory()`.

Run via:
    py -3.15 -m ps_studio.photoshop_mcp_server
"""

from __future__ import annotations

import json
import sys
import traceback
from pathlib import Path
from typing import Any, Dict, List, Optional

from .asset_generator import AssetGenerator
from .brand_manager import BrandManager
from .project_workspace import DEFAULT_WORKSPACE_ROOT, ProjectWorkspace
from .ps2024_bridge import PS2024Bridge, STANDARD_GROUPS
from .ps_state_watcher import PSStateWatcher
from .tutorial_overlay import TutorialHighlightOverlay


SERVER_INFO = {
    "name": "photosop-ai-studio-ps2024",
    "version": "4.0.0",
}
PROTOCOL_VERSION = "2024-11-05"


MCP_TOOLS: List[Dict[str, Any]] = [
    {
        "name": "ps_get_state",
        "description": "Inspect Adobe Photoshop 2024 connection, active document, current tool, and full layer tree fingerprint.",
        "inputSchema": {"type": "object", "properties": {}, "required": []},
    },
    {
        "name": "ps_list_projects",
        "description": "List all isolated Photoshop 2024 projects under D:\\PhoToSop_AI_Studio\\projects\\.",
        "inputSchema": {"type": "object", "properties": {}, "required": []},
    },
    {
        "name": "ps_create_project",
        "description": "Create a new isolated PS 2024 project with 6 modular groups and save <Slug>_Main.psd.",
        "inputSchema": {
            "type": "object",
            "properties": {
                "name": {"type": "string"},
                "preset": {"type": "string", "enum": ["square", "poster", "banner", "print_a4"]},
                "width": {"type": "integer"},
                "height": {"type": "integer"},
                "active_brand": {"type": "string"},
            },
            "required": ["name"],
        },
    },
    {
        "name": "ps_open_project",
        "description": "Open an existing project's Main.psd in Adobe Photoshop 2024.",
        "inputSchema": {
            "type": "object",
            "properties": {"project_dir": {"type": "string"}},
            "required": ["project_dir"],
        },
    },
    {
        "name": "ps_place_smart_object",
        "description": "Place a local/generated image into Photoshop 2024 as an Embedded Smart Object (optionally running 100% Native Photoshop 2024 Select Subject + Layer Mask + Contact Shadow in 1 suspendHistory step).",
        "inputSchema": {
            "type": "object",
            "properties": {
                "file_path": {"type": "string"},
                "name": {"type": "string"},
                "project_dir": {"type": "string"},
                "group_name": {"type": "string"},
                "run_native_cutout": {"type": "boolean"},
                "x": {"type": "number"},
                "y": {"type": "number"},
                "width": {"type": "number"},
                "replace_layer_id": {"type": "integer"},
            },
            "required": ["file_path"],
        },
    },
    {
        "name": "ps_execute_batch",
        "description": "Run a sequence of Action Manager / DOM operations inside ONE suspendHistory() entry (1 Ctrl+Z undoes all).",
        "inputSchema": {
            "type": "object",
            "properties": {
                "history_name": {"type": "string"},
                "operations": {"type": "array", "items": {"type": "object"}},
            },
            "required": ["history_name", "operations"],
        },
    },
    {
        "name": "ps_add_text_layer",
        "description": "Add an editable Vietnamese Unicode Type Layer into [05] TYPOGRAPHY & BADGES.",
        "inputSchema": {
            "type": "object",
            "properties": {
                "text": {"type": "string"},
                "name": {"type": "string"},
                "x": {"type": "number"},
                "y": {"type": "number"},
                "font_name": {"type": "string"},
                "font_size": {"type": "number"},
                "hex_color": {"type": "string"},
            },
            "required": ["text"],
        },
    },
    {
        "name": "ps_export_preview",
        "description": "Export a PNG preview of the active Photoshop 2024 canvas (resized to max_dim, default 1024px).",
        "inputSchema": {
            "type": "object",
            "properties": {
                "output_path": {"type": "string"},
                "max_dim": {"type": "integer"},
            },
            "required": ["output_path"],
        },
    },
    {
        "name": "ps_save_snapshot",
        "description": "Capture a numbered Snapshot (PNG + PSD) and rolling Auto-Save for a project.",
        "inputSchema": {
            "type": "object",
            "properties": {
                "project_dir": {"type": "string"},
                "label": {"type": "string"},
            },
            "required": ["project_dir", "label"],
        },
    },
    {
        "name": "ps_undo",
        "description": "Undo N steps in the active Photoshop 2024 document.",
        "inputSchema": {
            "type": "object",
            "properties": {"steps": {"type": "integer"}},
            "required": [],
        },
    },
    {
        "name": "ps_brand_list",
        "description": "List all saved Brand Guidelines in D:\\PhoToSop_AI_Studio\\brands\\.",
        "inputSchema": {"type": "object", "properties": {}, "required": []},
    },
    {
        "name": "ps_brand_bind",
        "description": "Bind a saved brand_slug to a specific project's project_meta.json.",
        "inputSchema": {
            "type": "object",
            "properties": {
                "project_dir": {"type": "string"},
                "brand_slug": {"type": "string"},
            },
            "required": ["project_dir", "brand_slug"],
        },
    },
    {
        "name": "ps_tutorial_highlight",
        "description": "Show or hide the Win32 click-through Neon Highlight overlay over Photoshop 2024.",
        "inputSchema": {
            "type": "object",
            "properties": {
                "action": {"type": "string", "enum": ["start", "stop"]},
                "steps": {"type": "array", "items": {"type": "object"}},
            },
            "required": ["action"],
        },
    },
]


class PhotoshopMCPServer:
    """JSON-RPC 2.0 MCP Server wrapping PS2024Bridge, Workspace, BrandManager, and Tutorial."""

    def __init__(self, workspace_root: Path | str = DEFAULT_WORKSPACE_ROOT) -> None:
        self.workspace_root = Path(workspace_root)
        self.bridge = PS2024Bridge(auto_launch=True)
        self.workspace = ProjectWorkspace(self.workspace_root)
        self.brand_mgr = BrandManager(self.workspace_root)
        self.asset_gen = AssetGenerator(self.workspace_root)
        self.tutorial = TutorialHighlightOverlay(self.workspace_root, bridge=self.bridge)

    def list_tools(self) -> List[Dict[str, Any]]:
        return list(MCP_TOOLS)

    def call_tool(self, name: str, args: Dict[str, Any]) -> Dict[str, Any]:
        if name == "ps_get_state":
            return {
                "app": self.bridge.get_app_info(),
                "fingerprint": self.bridge.get_layer_tree_fingerprint(),
            }
        if name == "ps_list_projects":
            return {"projects": self.workspace.list_projects()}
        if name == "ps_create_project":
            pdir, meta = self.workspace.create_project(
                name=args["name"],
                preset=args.get("preset", "square"),
                width=args.get("width"),
                height=args.get("height"),
                active_brand=args.get("active_brand"),
                bridge=self.bridge,
                init_standard_groups=True,
            )
            PSStateWatcher(pdir).record_ai_checkpoint(self.bridge, label="mcp_create_project")
            return {"project_dir": str(pdir), "meta": meta.to_dict()}
        if name == "ps_open_project":
            pdir, meta = self.workspace.open_project(args["project_dir"], bridge=self.bridge)
            return {"project_dir": str(pdir), "meta": meta.to_dict()}
        if name == "ps_place_smart_object":
            file_path = Path(args["file_path"])
            asset_name = args.get("name") or file_path.stem
            if (args.get("run_native_cutout") or args.get("run_onnx_cutout")) and args.get("project_dir"):
                pdir = Path(args["project_dir"])
                brand = self.brand_mgr.get_project_active_brand(pdir)
                res = self.asset_gen.generate_and_place_in_photoshop(
                    bridge=self.bridge,
                    project_dir=pdir,
                    asset_name=asset_name,
                    local_source_path=file_path,
                    brand=brand,
                    x=args.get("x"),
                    y=args.get("y"),
                    width=args.get("width"),
                    replace_layer_id=args.get("replace_layer_id"),
                    allow_remote_api=False,
                    history_label=f"MCP: Place {asset_name}",
                )
                PSStateWatcher(pdir).record_ai_checkpoint(self.bridge, label="mcp_place_asset")
                return {
                    "ok": res.ok,
                    "smart_object_id": res.smart_object_id,
                    "cutout_path": str(res.cutout_path),
                    "shadow_path": str(res.shadow_path) if res.shadow_path else None,
                }
            meta = self.bridge.place_embedded_smart_object(
                file_path=file_path,
                name=asset_name,
                group_name=args.get("group_name", STANDARD_GROUPS[2]),
                x=args.get("x"),
                y=args.get("y"),
                width=args.get("width"),
            )
            return {"ok": True, "layer": meta}
        if name == "ps_execute_batch":
            return self.bridge.execute_batch(args["history_name"], args["operations"])
        if name == "ps_add_text_layer":
            return self.bridge.add_text_layer(
                text=args["text"],
                name=args.get("name"),
                group_name=STANDARD_GROUPS[4],
                x=float(args.get("x", 540.0)),
                y=float(args.get("y", 200.0)),
                font_name=args.get("font_name", "Arial-BoldMT"),
                font_size=float(args.get("font_size", 48.0)),
                hex_color=args.get("hex_color", "#FFFFFF"),
            )
        if name == "ps_export_preview":
            return self.bridge.export_png(
                args["output_path"], max_dim=int(args.get("max_dim", 1024))
            )
        if name == "ps_save_snapshot":
            pdir = Path(args["project_dir"])
            snap = self.workspace.create_snapshot(pdir, self.bridge, label=args["label"], save_psd=True)
            autosave = self.workspace.save_autosave(pdir, self.bridge)
            return {"snapshot": snap.__dict__, "autosave": str(autosave)}
        if name == "ps_undo":
            return self.bridge.undo(int(args.get("steps", 1)))
        if name == "ps_brand_list":
            return {"brands": [b.to_dict() for b in self.brand_mgr.list_brands()]}
        if name == "ps_brand_bind":
            meta_path, prof = self.brand_mgr.bind_brand_to_project(
                args["project_dir"], args["brand_slug"]
            )
            return {"meta_path": str(meta_path), "active_brand": prof.brand_slug}
        if name == "ps_tutorial_highlight":
            if args.get("action") == "start":
                return self.tutorial.start_tutorial(args.get("steps") or [])
            return self.tutorial.stop_tutorial()
        raise ValueError(f"Unknown MCP tool: {name}")

    # ------------------------------------------------------------------
    # JSON-RPC 2.0 Dispatcher
    # ------------------------------------------------------------------
    def handle_request(self, req: Dict[str, Any]) -> Optional[Dict[str, Any]]:
        req_id = req.get("id")
        method = req.get("method", "")
        params = req.get("params") or {}

        # Notifications carry no id and expect no response
        if method.startswith("notifications/"):
            return None

        try:
            if method == "initialize":
                result = {
                    "protocolVersion": PROTOCOL_VERSION,
                    "capabilities": {"tools": {}},
                    "serverInfo": SERVER_INFO,
                }
            elif method == "ping":
                result = {}
            elif method == "tools/list":
                result = {"tools": self.list_tools()}
            elif method == "tools/call":
                tool_name = params.get("name", "")
                tool_args = params.get("arguments") or {}
                out = self.call_tool(tool_name, tool_args)
                result = {
                    "content": [{"type": "text", "text": json.dumps(out, ensure_ascii=False, indent=2)}],
                    "isError": False,
                }
            else:
                return {
                    "jsonrpc": "2.0",
                    "id": req_id,
                    "error": {"code": -32601, "message": f"Method not found: {method}"},
                }
            return {"jsonrpc": "2.0", "id": req_id, "result": result}
        except Exception as exc:
            if method == "tools/call":
                return {
                    "jsonrpc": "2.0",
                    "id": req_id,
                    "result": {
                        "content": [{"type": "text", "text": f"Error: {exc}\n{traceback.format_exc()}"}],
                        "isError": True,
                    },
                }
            return {
                "jsonrpc": "2.0",
                "id": req_id,
                "error": {"code": -32000, "message": str(exc)},
            }

    def serve_stdio(self) -> None:
        """Serve JSON-RPC 2.0 over stdin/stdout (newline-delimited MCP stdio transport)."""
        stdin = sys.stdin.buffer
        stdout = sys.stdout.buffer
        try:
            while True:
                line = stdin.readline()
                if not line:
                    break
                text = line.decode("utf-8", errors="replace").strip()
                if not text:
                    continue
                # Handle optional Content-Length framing transparently
                if text.lower().startswith("content-length:"):
                    length = int(text.split(":", 1)[1].strip())
                    # Consume blank header separator line
                    while True:
                        hdr = stdin.readline()
                        if not hdr or hdr in (b"\r\n", b"\n"):
                            break
                    payload_bytes = stdin.read(length)
                    text = payload_bytes.decode("utf-8", errors="replace").strip()
                    framed = True
                else:
                    framed = False

                try:
                    req = json.loads(text)
                except Exception:
                    continue

                resp = self.handle_request(req)
                if resp is None:
                    continue
                encoded = json.dumps(resp, ensure_ascii=False).encode("utf-8")
                if framed:
                    header = f"Content-Length: {len(encoded)}\r\n\r\n".encode("ascii")
                    stdout.write(header + encoded)
                else:
                    stdout.write(encoded + b"\n")
                stdout.flush()
        finally:
            self.tutorial.shutdown()


def list_mcp_tools() -> List[Dict[str, Any]]:
    return list(MCP_TOOLS)


def main() -> None:
    server = PhotoshopMCPServer(DEFAULT_WORKSPACE_ROOT)
    server.serve_stdio()


if __name__ == "__main__":
    main()
