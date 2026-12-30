from fastmcp import FastMCP
from fastmcp.apps import AppConfig, ResourceCSP, ResourcePermissions

mcp = FastMCP("Demo")

@mcp.tool(app=AppConfig(resource_uri="ui://test/index.html"))
def test_tool():
    return {"message":"All Configurations working!"}

@mcp.resource(
    "ui://test/index.html",
    app=AppConfig(
        csp=ResourceCSP(
            resource_domains=["https://cdn.example.com"],
            connect_domains=["https://api.example.com"]
        ),
        permissions=ResourcePermissions(
            clipboard_write={}
        )
    )
)
def test_ui():
    return """
    <html>
        <head>
            <meta charset="utf-8" />
            <title>MCP Apps Test</title>
            <style>
                :root {
                    color-scheme: light dark;
                    --bg: #0f172a;
                    --card: #1e293b;
                    --accent: #38bdf8;
                    --text: #e2e8f0;
                    --muted: #94a3b8;
                    --success: #34d399;
                }
                * { box-sizing: border-box; }
                body {
                    margin: 0;
                    min-height: 100vh;
                    display: flex;
                    align-items: center;
                    justify-content: center;
                    font-family: "Segoe UI", system-ui, -apple-system, sans-serif;
                    background: radial-gradient(1200px 600px at 20% 10%, #1e3a8a55, transparent 60%),
                                radial-gradient(900px 500px at 80% 90%, #0ea5e955, transparent 60%),
                                var(--bg);
                    color: var(--text);
                    padding: 24px;
                }
                .card {
                    width: 100%;
                    max-width: 460px;
                    background: linear-gradient(180deg, #1e293b, #0f172a);
                    border: 1px solid #334155;
                    border-radius: 16px;
                    padding: 32px 28px;
                    box-shadow: 0 20px 60px rgba(0,0,0,.45), 0 0 0 1px rgba(56,189,248,.08);
                    text-align: center;
                    position: relative;
                    overflow: hidden;
                }
                .card::before {
                    content: "";
                    position: absolute;
                    inset: -2px;
                    background: conic-gradient(from 180deg, transparent, #38bdf855, transparent 30%);
                    filter: blur(24px);
                    z-index: 0;
                }
                .card > * { position: relative; z-index: 1; }
                .badge {
                    display: inline-flex;
                    align-items: center;
                    gap: 6px;
                    padding: 6px 12px;
                    border-radius: 999px;
                    background: #0ea5e922;
                    border: 1px solid #38bdf855;
                    color: var(--accent);
                    font-size: 12px;
                    letter-spacing: .08em;
                    text-transform: uppercase;
                    margin-bottom: 18px;
                }
                .dot { width: 8px; height: 8px; border-radius: 50%; background: var(--success); box-shadow: 0 0 8px var(--success); }
                h1 { margin: 0 0 6px; font-size: 26px; font-weight: 700; }
                .subtitle { color: var(--muted); font-size: 14px; margin-bottom: 24px; }
                .result {
                    background: #0b1220;
                    border: 1px solid #1e3a5f;
                    border-radius: 12px;
                    padding: 20px 16px;
                    font-size: 18px;
                    font-weight: 600;
                    color: var(--success);
                    min-height: 56px;
                    display: flex;
                    align-items: center;
                    justify-content: center;
                    transition: all .25s ease;
                }
                .result.loading { color: var(--muted); font-size: 14px; font-weight: 400; }
                .meta { margin-top: 18px; color: var(--muted); font-size: 12px; }
                .spinner {
                    width: 18px; height: 18px;
                    border: 2px solid #334155;
                    border-top-color: var(--accent);
                    border-radius: 50%;
                    animation: spin 0.8s linear infinite;
                    margin-right: 8px;
                }
                @keyframes spin { to { transform: rotate(360deg); } }
                .loading-row { display: inline-flex; align-items: center; }
            </style>
        </head>
        <body>
            <div class="card">
                <span class="badge"><span class="dot"></span> MCP App</span>
                <h1>All Configurations Working</h1>
                <p class="subtitle">Custom HTML app launched from FastMCP</p>
                <div id="result" class="result loading">
                    <span class="loading-row"><span class="spinner"></span>Waiting for tool result…</span>
                </div>
                <p class="meta">Tool: test_tool · Resource: ui://test/index.html</p>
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

                    window.addEventListener("message", (e) => {
                        const data = e.data;
                        if (!data || typeof data !== "object") return;
                        if (data.id != null && pending.has(data.id)) {
                            const resolve = pending.get(data.id);
                            pending.delete(data.id);
                            resolve(data);
                            return;
                        }
                        if (data.method === "ui/notifications/tool-result") {
                            const params = data.params || {};
                            const result = params.result || params;
                            const el = document.getElementById("result");
                            if (!el) return;
                            let message = "All Configurations working!";
                            try {
                                const text = result?.content?.[0]?.text;
                                if (text) {
                                    const parsed = JSON.parse(text);
                                    if (parsed && parsed.message) message = parsed.message;
                                } else if (result?.message) {
                                    message = result.message;
                                }
                            } catch (err) { /* keep default */ }
                            el.classList.remove("loading");
                            el.textContent = message;
                        }
                    });

                    request("ui/initialize", {
                        appCapabilities: {},
                        appInfo: { name: "MCP Apps Test", version: "1.0.0" },
                        protocolVersion: "2026-01-26"
                    }).then(() => {
                        send({ jsonrpc: "2.0", method: "ui/notifications/initialized" });
                    });
                })();
            </script>
        </body>
    </html>
    """
if __name__ == "__main__":
    mcp.run()