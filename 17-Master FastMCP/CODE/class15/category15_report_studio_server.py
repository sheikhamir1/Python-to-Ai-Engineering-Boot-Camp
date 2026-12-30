"""Category 15 — Generative UI & Custom HTML: "Dynamic Report Studio"

Problem:
    I want the LLM to design arbitrary UIs at runtime (Generative UI), or
    I need a UI that Prefab can't build (maps, 3D, my own React app).  How
    do I go beyond the prefab components?

This file is the SERVER part.  It demonstrates:
    - A custom HTML app loaded as a ``ui://`` resource with ``AppConfig``
    - CSP and sandbox permissions for the iframe
    - The ``GenerativeUI`` provider (LLM writes Prefab code; requires Deno
      for server-side Pyodide validation)
    - A data tool the LLM can use to feed generated UIs

Run it with:
    fastmcp run category15_report_studio_server.py


AppConfig:-

@mcp.tool(app=AppConfig(resource_uri="ui://dashboard/index.html"))

@mcp.resource(
"ui://dashboard/index.html", 
app=AppConfig(csp=ResourceCSP=["https://cdn.explain.com"] , connect_domain=["https://api.example.com"])
)

@mcp.resource(
    "ui://my-app/index.html",
    app=AppConfig(
        permissions=ResourcePermissions(
            camera={},
            microphone={},
            geolocation={},
            clipboard_write={}
        )
    )
)
"""

from __future__ import annotations

from fastmcp import FastMCP
from fastmcp.apps.config import AppConfig, ResourceCSP, ResourcePermissions
from fastmcp.apps.generative import GenerativeUI

mcp = FastMCP("report-studio")

# Generative UI provider: lets the LLM write Prefab Python code at runtime.
# Requires Deno for server-side Pyodide validation; the tools still register
# without it, but execution will fail until Deno is installed.
mcp.add_provider(GenerativeUI())

# ---------------------------------------------------------------------------
# Custom HTML app: an interactive map component Prefab can't build.
# ---------------------------------------------------------------------------

MAP_HTML = """<!DOCTYPE html>
<html lang="en">
<head>
  <meta charset="utf-8" />
  <title>Map Viewer</title>
  <style>
    :root { color-scheme: light dark; }
    * { box-sizing: border-box; }
    body {
      margin: 0;
      min-height: 100vh;
      display: flex;
      align-items: center;
      justify-content: center;
      font-family: "Segoe UI", system-ui, -apple-system, sans-serif;
      background: radial-gradient(1000px 500px at 15% 10%, #1d4ed855, transparent 60%),
                  radial-gradient(900px 500px at 85% 90%, #0ea5e955, transparent 60%),
                  #0f172a;
      color: #e2e8f0;
      padding: 20px;
    }
    .card {
      width: 100%;
      max-width: 560px;
      background: linear-gradient(180deg, #1e293b, #0f172a);
      border: 1px solid #334155;
      border-radius: 18px;
      overflow: hidden;
      box-shadow: 0 24px 70px rgba(0,0,0,.5), 0 0 0 1px rgba(56,189,248,.1);
    }
    .header {
      padding: 20px 22px 14px;
      display: flex;
      align-items: center;
      justify-content: space-between;
      border-bottom: 1px solid #1e3a5f;
    }
    .title { display: flex; align-items: center; gap: 10px; font-size: 18px; font-weight: 700; }
    .pin { width: 28px; height: 28px; border-radius: 50% 50% 50% 0; background: #ef4444; transform: rotate(-45deg); position: relative; }
    .pin::after { content: ""; position: absolute; inset: 6px; background: #fff; border-radius: 50%; }
    .loc { color: #38bdf8; font-size: 14px; font-weight: 600; }
    .map-wrap { position: relative; width: 100%; height: 340px; background: #0b1220; }
    iframe { width: 100%; height: 100%; border: 0; display: block; }
    .footer { padding: 12px 22px; font-size: 12px; color: #94a3b8; display: flex; align-items: center; justify-content: space-between; }
    .badge { padding: 4px 10px; border-radius: 999px; background: #0ea5e922; border: 1px solid #38bdf855; color: #38bdf8; font-size: 11px; letter-spacing: .06em; text-transform: uppercase; }
    .loading { position: absolute; inset: 0; display: flex; align-items: center; justify-content: center; color: #94a3b8; font-size: 14px; background: #0b1220; }
    .spinner { width: 18px; height: 18px; border: 2px solid #334155; border-top-color: #38bdf8; border-radius: 50%; animation: spin .8s linear infinite; margin-right: 8px; }
    @keyframes spin { to { transform: rotate(360deg); } }
  </style>
</head>
<body>
  <div class="card">
    <div class="header">
      <div class="title"><span class="pin"></span> Interactive Map</div>
      <span class="loc" id="loc">Delhi</span>
    </div>
    <div class="map-wrap">
      <div id="loading" class="loading"><span class="spinner"></span>Loading map…</div>
      <iframe id="mapFrame" loading="lazy" referrerpolicy="no-referrer-when-downgrade"
        src="https://www.google.com/maps?q=Delhi&output=embed"></iframe>
    </div>
    <div class="footer">
      <span>Powered by Google Maps</span>
      <span class="badge">Custom HTML App</span>
    </div>
  </div>
  <script>
    (function () {
      const parentWin = window.parent;
      if (parentWin === window) return;
      let nextId = 1;
      const pending = new Map();
      function send(msg) { parentWin.postMessage(msg, "*"); }
      function request(method, params) {
        const id = nextId++;
        return new Promise((resolve) => {
          pending.set(id, resolve);
          send({ jsonrpc: "2.0", id, method, params });
        });
      }
      function updateLocation(loc) {
        if (!loc) return;
        document.getElementById('loc').textContent = loc;
        const frame = document.getElementById('mapFrame');
        frame.src = "https://www.google.com/maps?q=" + encodeURIComponent(loc) + "&output=embed";
        const loading = document.getElementById('loading');
        if (loading) loading.style.display = 'none';
      }
      window.addEventListener("message", (e) => {
        const data = e.data;
        if (!data || typeof data !== "object") return;
        if (data.id != null && pending.has(data.id)) {
          const resolve = pending.get(data.id);
          pending.delete(data.id);
          resolve(data);
          return;
        }
        if (data.method === "ui/notifications/tool-input") {
          const params = data.params || {};
          const args = params.arguments || params.args || {};
          updateLocation(args.location);
        }
        if (data.method === "ui/notifications/tool-result") {
          const params = data.params || {};
          let loc = (params.arguments || {}).location;
          if (!loc) {
            try {
              const text = params.result?.content?.[0]?.text;
              if (text) {
                const parsed = JSON.parse(text);
                // tool returns a status string; fall back to arguments not present, keep current
              }
            } catch (err) { /* ignore */ }
          }
          // Also accept location from structuredContent if present
          if (!loc && params.result?.structuredContent?.location) loc = params.result.structuredContent.location;
          if (loc) updateLocation(loc);
        }
      });
      request("ui/initialize", {
        appCapabilities: {},
        appInfo: { name: "Map Viewer", version: "1.0.0" },
        protocolVersion: "2026-01-26"
      }).then(() => {
        send({ jsonrpc: "2.0", method: "ui/notifications/initialized" });
      });
      // hide loading once iframe loads
      document.getElementById('mapFrame').addEventListener('load', () => {
        const loading = document.getElementById('loading');
        if (loading) loading.style.display = 'none';
      });
    })();
  </script>
</body>
</html>
"""


@mcp.resource("ui://map-viewer/main", mime_type="text/html;profile=mcp-app", app=AppConfig(
    csp=ResourceCSP(
        resource_domains=["https://www.google.com", "https://maps.google.com", "https://maps.googleapis.com"],
        connect_domains=["https://maps.googleapis.com", "https://www.google.com"],
    ),
    permissions=ResourcePermissions(clipboard_write={}),
))
def map_viewer_html() -> str:
    """Return the custom HTML for the interactive map component.

    Custom HTML apps give full control over rendering (maps, 3D, bespoke
    React apps) that Prefab's component library can't express.  The HTML is
    served as a ``ui://`` resource and referenced by an ``AppConfig``.
    """
    return MAP_HTML


@mcp.tool(app=AppConfig(
    resource_uri="ui://map-viewer/main",
    csp=ResourceCSP(
        resource_domains=["https://www.google.com", "https://maps.google.com", "https://maps.googleapis.com"],
        connect_domains=["https://maps.googleapis.com", "https://www.google.com"],
    ),
    permissions=ResourcePermissions(clipboard_write={}),
))
def show_map(location: str = "Delhi") -> str:
    """Show an interactive map centered on *location*.

    The tool result is rendered using the custom HTML resource instead of
    a Prefab tree, giving full control over the UI.

    Args:
        location: City to center the map on.

    Returns:
        A short status string.
    """
    return f"Map centered on {location}"


# ---------------------------------------------------------------------------
# Data tool the LLM can feed to a generated UI
# ---------------------------------------------------------------------------


@mcp.tool()
def sales_data() -> list[dict]:
    """Return sample sales data for a generated dashboard."""
    return [
        {"month": "Jan", "sales": 120},
        {"month": "Feb", "sales": 180},
        {"month": "Mar", "sales": 150},
        {"month": "Apr", "sales": 220},
    ]


if __name__ == "__main__":
    mcp.run()
