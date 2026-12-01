from fastapi import FastAPI, Depends
from fastapi.responses import HTMLResponse
from fastapi.middleware.cors import CORSMiddleware
from datetime import datetime, timezone
from contextlib import asynccontextmanager
import asyncio
from sqlalchemy.orm import Session

from app.asset_routes import router as asset_router
from app.alert_routes import router as alert_router
from app.incident_routes import router as incident_router
from app.database import get_db
from app.models import Asset, Alert, Incident
from app.monitoring import monitor_assets
from app.auth_routes import router as auth_router
from app.security import get_current_user

@asynccontextmanager
async def lifespan(app: FastAPI):
    monitoring_task = asyncio.create_task(monitor_assets())
    print("AEGIS X Asset Monitoring Started!")

    yield

    monitoring_task.cancel()
    try:
        await monitoring_task
    except asyncio.CancelledError:
        pass

    print("AEGIS X Asset Monitoring Stopped!")


app = FastAPI(
    title="AEGIS X",
    description="Unified Cyber Defense and Security Monitoring Platform",
    version="1.0.0",
    lifespan=lifespan
)

# === AEGIS X SWAGGER BRANDING ===
# Updates documentation metadata and Swagger UI behavior only.
app.title = "AEGIS X | Cyber Defense API"
app.description = (
    "AEGIS X Cyber Defense Platform API. "
    "Use the Authorize control to provide a valid bearer access token "
    "for protected endpoints. Interactive requests are sent to this backend."
)
app.version = "1.0.0"
app.swagger_ui_parameters = {
    "deepLinking": True,
    "displayRequestDuration": True,
    "filter": True,
    "persistAuthorization": True,
    "syntaxHighlight": {"activated": True, "theme": "obsidian"},
}
# === END AEGIS X SWAGGER BRANDING ===

app.add_middleware(
    CORSMiddleware,
    allow_origins=[
        "http://localhost:5173",
        "http://127.0.0.1:5173",
        "http://aegisx.test",
        "https://aegisx.test"
    ],
    allow_credentials=False,
    allow_methods=["*"],
    allow_headers=["*"]
)

app.include_router(asset_router)
app.include_router(alert_router)
app.include_router(incident_router)
app.include_router(auth_router)

@app.get("/", response_class=HTMLResponse)
def home():
    return """<!doctype html>
<html lang="en">
<head>
<meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1">
<title>AEGIS X | Cyber Defense Core</title>
<style>
:root{color-scheme:dark;font-family:Inter,Segoe UI,Arial,sans-serif;background:#070d17;color:#eaf2ff}
*{box-sizing:border-box}body{margin:0;min-height:100vh;background:radial-gradient(ellipse at 80% 0%,#12365a66,transparent 40%),linear-gradient(135deg,#070d17,#0b1728 60%,#070d17)}
.wrap{max-width:1100px;margin:auto;padding:34px 28px}.nav{display:flex;justify-content:space-between;align-items:center;border-bottom:1px solid #243951;padding:8px 0 24px}
.brand{display:flex;align-items:center;gap:13px}.mark{width:48px;height:48px;border:1px solid #397eb2;border-radius:15px;display:grid;place-items:center;background:linear-gradient(145deg,#17466d,#10243c);color:#83d2ff;font-size:25px;font-weight:800}
.brand strong{font-size:22px;letter-spacing:2px}.brand strong span{color:#58baff}.brand small{display:block;color:#7793b3;font-size:9px;letter-spacing:2px;margin-top:4px}
.pill{border:1px solid #236b51;background:#103528;color:#73e0ae;padding:8px 13px;border-radius:30px;font-size:11px;letter-spacing:1px}
.hero{padding:78px 0 48px;max-width:760px}.eyebrow{color:#69bfff;letter-spacing:3px;font-size:11px;font-weight:700}.hero h1{font-size:clamp(38px,6vw,64px);line-height:1.04;letter-spacing:-2px;margin:18px 0}.hero h1 span{color:#59baff}.hero p{font-size:16px;line-height:1.8;color:#91a9c5;max-width:650px}
.actions{display:flex;gap:12px;flex-wrap:wrap;margin-top:28px}.btn{display:inline-block;text-decoration:none;padding:13px 18px;border-radius:10px;font-weight:700;font-size:13px}.primary{background:linear-gradient(100deg,#1685c9,#245ca8);color:white;border:1px solid #419ad2}.secondary{border:1px solid #34506e;color:#c6d9ed;background:#101f32}
.grid{display:grid;grid-template-columns:repeat(3,1fr);gap:16px;margin-top:22px}.card{padding:22px;border:1px solid #263c56;border-radius:15px;background:linear-gradient(145deg,#13243a,#0d1a2c);min-height:142px}.card small{color:#7996b7;letter-spacing:1.5px;font-size:10px}.card strong{display:block;font-size:21px;margin:13px 0 7px}.card p{color:#829ab6;font-size:12px;margin:0;line-height:1.6}
footer{border-top:1px solid #243951;margin-top:45px;padding:20px 0;color:#627e9e;font-size:11px;display:flex;justify-content:space-between;gap:10px;flex-wrap:wrap}
@media(max-width:700px){.grid{grid-template-columns:1fr}.hero{padding-top:54px}.nav{align-items:flex-start;gap:15px;flex-direction:column}}
.docs-link {
    display: inline-flex;
    align-items: center;
    padding: 10px 16px;
    border: 1px solid #31566a;
    border-radius: 10px;
    background: #102432;
    color: #54d6c8;
    font-size: 12px;
    font-weight: 700;
    text-decoration: none;
    white-space: nowrap;
}

.docs-link:hover {
    background: #173849;
}
.docs-button {
    display: inline-flex;
    align-items: center;
    gap: 12px;
    padding: 11px 16px;
    border: 1px solid #31566a;
    border-radius: 12px;
    background: linear-gradient(135deg, #142d3d, #102432);
    color: #54d6c8;
    text-decoration: none;
    transition: all .25s ease;
    box-shadow: 0 5px 20px rgba(0,0,0,.15);
}

.docs-button:hover {
    transform: translateY(-2px);
    border-color: #54d6c8;
    box-shadow: 0 8px 25px rgba(84,214,200,.15);
}

.docs-icon {
    width: 35px;
    height: 35px;
    display: grid;
    place-items: center;
    border-radius: 9px;
    background: #54d6c81a;
    font-size: 20px;
}

.docs-text {
    display: flex;
    flex-direction: column;
}

.docs-text strong {
    font-size: 12px;
    letter-spacing: .5px;
}

.docs-text small {
    color: #91a2ba;
    font-size: 10px;
}

.docs-arrow {
    font-size: 18px;
    margin-left: 5px;
}
</style></head>
<body><div class="wrap">
<header class="nav"><div class="brand"><div class="mark">A</div><div><strong>AEGIS <span>X</span></strong><small>CYBER DEFENSE CORE</small></div></div><div class="pill">â— BACKEND SERVICE ONLINE</div></header>
<main><section class="hero"><div class="eyebrow">UNIFIED SECURITY MONITORING</div><h1>See threats.<br><span>Stay ahead.</span></h1><p>AEGIS X is the backend core for asset visibility, security alert management, incident tracking and continuous infrastructure monitoring.</p>
<div class="actions"><a class="btn primary" href="https://aegisx.test/">Open Security Dashboard â†—</a><a class="btn secondary" href="/docs">API Documentation â†—</a><a class="btn secondary" href="/redoc">ReDoc â†—</a></div></section>
<section class="grid"><article class="card"><small>CORE SERVICE</small><strong>FastAPI</strong><p>REST API and authenticated security operations.</p></article><article class="card"><small>MONITORING</small><strong>Asset heartbeat</strong><p>Tracks asset availability and stale heartbeat events.</p></article><article class="card"><small>SECURITY DATA</small><strong>Alerts & incidents</strong><p>Centralized security event and incident workflows.</p></article></section></main>
<footer><span>AEGIS X Â· PORTFOLIO EDITION</span><span>Backend status: <b style="color:#73e0ae">ONLINE</b> Â· API v1.0.0</span></footer>
</div></body></html>"""


@app.get("/api/health")
def health_check():
    return {
        "status": "healthy",
        "service": "AEGIS X Backend",
        "timestamp": datetime.now(timezone.utc).isoformat()
    }


@app.get("/api/dashboard")
def dashboard(
    current_user=Depends(get_current_user),
    db: Session = Depends(get_db)
):
    total_assets = db.query(Asset).count()
    online_assets = db.query(Asset).filter(Asset.status == "online").count()
    offline_assets = db.query(Asset).filter(Asset.status == "offline").count()
    unknown_assets = db.query(Asset).filter(Asset.status == "unknown").count()

    total_alerts = db.query(Alert).count()
    open_alerts = db.query(Alert).filter(Alert.status == "open").count()
    resolved_alerts = db.query(Alert).filter(Alert.status == "resolved").count()

    critical_alerts = db.query(Alert).filter(
        Alert.severity == "critical",
        Alert.status == "open"
    ).count()

    high_alerts = db.query(Alert).filter(
        Alert.severity == "high",
        Alert.status == "open"
    ).count()

    total_incidents = db.query(Incident).count()
    open_incidents = db.query(Incident).filter(Incident.status == "open").count()
    investigating_incidents = db.query(Incident).filter(
        Incident.status == "investigating"
    ).count()
    resolved_incidents = db.query(Incident).filter(
        Incident.status == "resolved"
    ).count()

    return {
        "security_status": "Monitoring",
        "assets": {
            "total": total_assets,
            "online": online_assets,
            "offline": offline_assets,
            "unknown": unknown_assets
        },
        "alerts": {
            "total": total_alerts,
            "open": open_alerts,
            "resolved": resolved_alerts,
            "critical": critical_alerts,
            "high": high_alerts
        },
        "incidents": {
            "total": total_incidents,
            "open": open_incidents,
            "investigating": investigating_incidents,
            "resolved": resolved_incidents
        }
    }

# === AEGIS X AUTOMATED BACKEND LANDING PAGE ===
# Intercepts only GET /; API routes, authentication, database and docs remain unchanged.
from fastapi.responses import HTMLResponse as _AEGIS_HTMLResponse


_AEGIS_BACKEND_HTML = r"""<!doctype html>
<html lang="en">
<head>
<meta charset="UTF-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<meta name="theme-color" content="#080d18">
<title>AEGIS X | Cyber Defense Core</title>
<style>
:root {
  color-scheme: dark;
  --bg: #070c16;
  --panel: #101a2a;
  --panel2: #0c1523;
  --line: #23364c;
  --text: #edf5ff;
  --muted: #91a3ba;
  --accent: #55e0dc;
  --green: #53d69b;
}
:root.light {
  color-scheme: light;
  --bg: #edf3f9;
  --panel: #ffffff;
  --panel2: #f5f8fc;
  --line: #dce5ef;
  --text: #142238;
  --muted: #60718a;
  --accent: #087f91;
  --green: #16885b;
}
* { box-sizing: border-box; }
body {
  margin: 0;
  min-height: 100vh;
  padding: 35px 24px;
  background:
    radial-gradient(ellipse at 75% 15%, #075d7040, transparent 38%),
    radial-gradient(ellipse at 10% 90%, #163b6650, transparent 42%),
    var(--bg);
  color: var(--text);
  font: 15px/1.6 Inter, "Segoe UI", Arial, sans-serif;
  transition: background .25s, color .25s;
}
body:before {
  content: "";
  position: fixed;
  inset: 0;
  pointer-events: none;
  opacity: .15;
  background-image:
    linear-gradient(#7890a010 1px, transparent 1px),
    linear-gradient(90deg, #7890a010 1px, transparent 1px);
  background-size: 42px 42px;
}
main { width: min(1080px, 100%); margin: auto; position: relative; }
.top {
  display: flex;
  align-items: center;
  justify-content: space-between;
  gap: 20px;
  margin-bottom: 75px;
}
.brand { display: flex; align-items: center; gap: 13px; }
.mark {
  width: 49px; height: 49px;
  display: grid; place-items: center;
  border: 1px solid #55e0dc65;
  border-radius: 15px;
  background: #55e0dc12;
  color: var(--accent);
  font-weight: 900;
  font-size: 17px;
  letter-spacing: -1px;
  box-shadow: 0 0 25px #55e0dc12;
}
.brand-name { font-size: 19px; font-weight: 850; letter-spacing: 2px; }
.brand-name span { color: var(--accent); }
.subbrand {
  color: var(--muted);
  font-size: 9px;
  letter-spacing: 2.2px;
  font-weight: 700;
}
.docs-button {
  width: 108px; height: 96px;
  display: flex; flex-direction: column;
  justify-content: center; align-items: center;
  gap: 7px;
  border: 1px solid #55e0dc55;
  border-radius: 16px;
  background: linear-gradient(145deg, #142c3c, #0b1726);
  color: #62e5df;
  text-decoration: none;
  font-size: 12px;
  font-weight: 750;
  transition: .2s ease;
}
.docs-button:hover {
  transform: translateY(-4px);
  border-color: var(--accent);
  box-shadow: 0 12px 32px #55e0dc20;
}
.docs-icon {
  width: 35px; height: 35px;
  display: grid; place-items: center;
  border-radius: 10px;
  background: #55e0dc18;
  font-size: 19px;
}
.hero {
  display: grid;
  grid-template-columns: 1.25fr .75fr;
  align-items: center;
  gap: 55px;
  padding: 48px 0 55px;
}
.eyebrow {
  display: flex; align-items: center; gap: 10px;
  color: var(--accent);
  font-size: 10px;
  font-weight: 800;
  letter-spacing: 2.5px;
}
.eyebrow:before {
  content: "";
  width: 23px; height: 2px;
  background: var(--accent);
}
h1 {
  margin: 23px 0 20px;
  font-size: clamp(42px, 6.5vw, 70px);
  line-height: 1.04;
  letter-spacing: -3px;
  font-weight: 800;
}
h1 span { color: var(--accent); }
.intro {
  max-width: 540px;
  margin: 0;
  color: var(--muted);
  font-size: 15px;
  line-height: 1.9;
}
.visual {
  min-height: 285px;
  display: grid;
  place-items: center;
  position: relative;
  border: 1px solid var(--line);
  border-radius: 25px;
  overflow: hidden;
  background:
    radial-gradient(circle at center, #55e0dc17, transparent 65%),
    var(--panel2);
}
.visual:before, .visual:after {
  content: "";
  position: absolute;
  width: 190px; height: 190px;
  border: 1px solid #55e0dc35;
  border-radius: 50%;
}
.visual:after { width: 245px; height: 245px; border-style: dashed; opacity: .6; }
.core {
  width: 105px; height: 105px;
  display: grid; place-items: center;
  border: 1px solid #55e0dc85;
  border-radius: 28px;
  background: linear-gradient(145deg, #18384a, #0b1929);
  color: var(--accent);
  font-size: 27px;
  font-weight: 900;
  box-shadow: 0 0 55px #55e0dc25;
  z-index: 1;
}
.node {
  position: absolute;
  width: 11px; height: 11px;
  border-radius: 50%;
  background: var(--accent);
  box-shadow: 0 0 15px var(--accent);
}
.node.one { top: 24%; left: 25%; }
.node.two { top: 26%; right: 22%; }
.node.three { bottom: 22%; left: 29%; }
.node.four { bottom: 20%; right: 25%; }
.visual-label {
  position: absolute;
  bottom: 20px;
  color: var(--muted);
  font-size: 9px;
  letter-spacing: 2px;
  font-weight: 800;
}
.status {
  display: flex;
  align-items: center;
  gap: 13px;
  padding: 19px 21px;
  margin-top: 28px;
  border: 1px solid color-mix(in srgb, var(--green) 35%, var(--line));
  border-radius: 15px;
  background: color-mix(in srgb, var(--green) 7%, var(--panel));
}
.dot {
  width: 9px; height: 9px;
  border-radius: 50%;
  background: var(--green);
  box-shadow: 0 0 13px var(--green);
  flex: none;
}
.status strong { font-size: 11px; letter-spacing: 1.5px; }
.status small { display: block; color: var(--muted); font-size: 11px; }
.running {
  margin-left: auto;
  color: var(--green);
  font-size: 10px;
  font-weight: 800;
  letter-spacing: 1.5px;
}
.section-label {
  margin: 47px 0 16px;
  color: var(--muted);
  font-size: 10px;
  font-weight: 800;
  letter-spacing: 2px;
}
.capabilities {
  display: grid;
  grid-template-columns: repeat(3, 1fr);
  gap: 14px;
}
.capability {
  padding: 22px;
  min-height: 120px;
  border: 1px solid var(--line);
  border-radius: 16px;
  background: var(--panel);
  transition: .2s ease;
}
.capability:hover {
  transform: translateY(-3px);
  border-color: #55e0dc70;
}
.cap-icon {
  color: var(--accent);
  font-size: 19px;
  margin-bottom: 10px;
}
.capability strong { display: block; font-size: 13px; }
.capability p {
  margin: 5px 0 0;
  color: var(--muted);
  font-size: 11px;
}
.theme {
  border: 1px solid var(--line);
  background: var(--panel);
  color: var(--text);
  border-radius: 10px;
  padding: 9px 13px;
  cursor: pointer;
  font: inherit;
  font-size: 11px;
}
.footer {
  display: flex;
  justify-content: space-between;
  gap: 15px;
  margin-top: 48px;
  padding-top: 20px;
  border-top: 1px solid var(--line);
  color: var(--muted);
  font-size: 9px;
  letter-spacing: 1.3px;
}
@media(max-width:720px) {
  body { padding: 22px 17px; }
  .top { margin-bottom: 35px; }
  .hero { grid-template-columns: 1fr; gap: 30px; padding: 25px 0; }
  .visual { min-height: 240px; }
  .capabilities { grid-template-columns: 1fr; }
  .footer { flex-direction: column; }
}
@media(max-width:420px) {
  .brand-name { font-size: 16px; }
  .subbrand { font-size: 8px; letter-spacing: 1.4px; }
  .docs-button { width: 82px; height: 82px; }
  h1 { letter-spacing: -2px; }
}


/* AEGIS X BACKEND HOME THEME CONTRAST FIX */
:root{--bg:#070c16;--panel:#101a2a;--panel2:#0c1523;--line:#23364c;--text:#edf5ff;--muted:#91a3ba;--accent:#55e0dc;--green:#53d69b}
:root.light{color-scheme:light;--bg:#edf3f9;--panel:#fff;--panel2:#f5f8fc;--line:#d5dfeb;--text:#142238;--muted:#52657d;--accent:#087f91;--green:#13794f}
html,body{min-height:100%}
body{background:var(--bg);color:var(--text)}
:root.light body{background:radial-gradient(ellipse at 75% 15%,#d8f0f2,transparent 38%),radial-gradient(ellipse at 10% 90%,#dce8f5,transparent 42%),var(--bg)}
:root.light .brand-name,:root.light h1,:root.light h2,:root.light h3,:root.light .capability strong,:root.light .status strong{color:var(--text)}
:root.light .subbrand,:root.light .intro,:root.light .status small,:root.light .section-label,:root.light .capability p,:root.light footer{color:var(--muted)}
:root.light .capability,:root.light .status,:root.light .version,:root.light .theme{background:var(--panel);border-color:var(--line);color:var(--text)}
:root.light .docs-button{background:#e7f3f5;border-color:#a9d6d8;color:#075d68}
:root.light .docs-button:hover{background:#d9eef0;color:#064d57}
:root.light .theme:hover{border-color:var(--accent);color:var(--accent)}
:root.light .running{color:#13794f}
:root.light .status{background:#e9f7ef;border-color:#b9e3cb}
:root.light .status strong{color:#145c3e}
:root.light .status small{color:#456b59}
:root.light .capability:hover{border-color:#8bbfc5}

</style>
</head>
<body>
<main>
<header class="top">
  <div class="brand">
    <div class="mark">AX</div>
    <div>
      <div class="brand-name">AEGIS <span>X</span></div>
      <div class="subbrand">CYBER DEFENSE WORKSPACE</div>
    </div>
  </div>
  <a href="/docs" class="docs-button" title="API Documentation">
    <span class="docs-icon">API</span>
    <strong>API Docs</strong>
  </a>
</header>

<section class="hero">
  <div>
    <div class="eyebrow">CYBER DEFENSE PLATFORM</div>
    <h1>Security operations.<br><span>Without blind spots.</span></h1>
    <p class="intro">
      A unified backend for infrastructure monitoring, security alert management,
      and incident response. One connected core for security operations.
    </p>
    <div class="status">
      <i class="dot"></i>
      <div>
        <strong>BACKEND SERVICE</strong>
        <small>AEGIS X core service</small>
      </div>
      <span class="running">RUNNING</span>
    </div>
  </div>

  <div class="visual" aria-label="AEGIS X connected security core">
    <span class="node one"></span>
    <span class="node two"></span>
    <span class="node three"></span>
    <span class="node four"></span>
    <div class="core">AX</div>
    <div class="visual-label">CONNECTED SECURITY CORE</div>
  </div>
</section>

<div class="section-label">CORE CAPABILITIES</div>
<section class="capabilities">
  <article class="capability">
    <div class="cap-icon">01</div>
    <strong>Infrastructure Monitoring</strong>
    <p>Asset visibility and system health tracking</p>
  </article>
  <article class="capability">
    <div class="cap-icon">02</div>
    <strong>Security Alerts</strong>
    <p>Centralized security event visibility</p>
  </article>
  <article class="capability">
    <div class="cap-icon">03</div>
    <strong>Incident Management</strong>
    <p>Incident tracking and response workflow</p>
  </article>
</section>

<footer class="footer">
  <span>AEGIS X | CYBER DEFENSE</span>
  <span>LOCAL DEVELOPMENT ENVIRONMENT</span>
</footer>

<div style="display:flex;justify-content:flex-end;margin-top:16px">
  <button class="theme" id="themeBtn" type="button">Light mode</button>
</div>
</main>

<script>
const root = document.documentElement;
const btn = document.getElementById("themeBtn");
let saved = null;
try { saved = localStorage.getItem("aegis_backend_theme"); } catch(e) {}
if (saved === "light") root.classList.add("light");

function paintTheme() {
  btn.textContent = root.classList.contains("light") ? "Dark mode" : "Light mode";
}
paintTheme();

btn.addEventListener("click", () => {
  root.classList.toggle("light");
  try {
    localStorage.setItem(
      "aegis_backend_theme",
      root.classList.contains("light") ? "light" : "dark"
    );
  } catch(e) {}
  paintTheme();
});
</script>
</body>
</html>"""


@app.middleware("http")
async def _aegis_backend_landing_page(request, call_next):
    if request.method == "GET" and request.url.path == "/":
        return _AEGIS_HTMLResponse(_AEGIS_BACKEND_HTML)
    return await call_next(request)
# === END AEGIS X AUTOMATED BACKEND LANDING PAGE ===

# === AEGIS X FULL SWAGGER UI REDESIGN ===
# Replaces only the visual page at GET /docs. API endpoints and OpenAPI remain unchanged.
from fastapi.responses import HTMLResponse as _AEGIS_SwaggerHTMLResponse

_AEGIS_SWAGGER_PAGE = r"""<!doctype html>
<html lang="en">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width,initial-scale=1">
<meta name="theme-color" content="#080d18">
<title>AEGIS X | API Control Center</title>
<style>
:root{color-scheme:dark;--bg:#080d18;--side:#0b1423;--panel:#101b2d;--panel2:#0c1728;--line:#243650;--text:#edf4ff;--muted:#91a4bd;--accent:#5de1ed;--green:#43d6a0;--red:#ff7785;--amber:#ffbd70;--shadow:0 18px 50px #0003}
:root.light{color-scheme:light;--bg:#f2f5fa;--side:#fff;--panel:#fff;--panel2:#f5f8fc;--line:#dbe4ef;--text:#17263d;--muted:#5d6f87;--accent:#087f91;--green:#13794f;--red:#c23c50;--amber:#9a5b12;--shadow:0 16px 40px #1d35570d}
*{box-sizing:border-box}html{scroll-behavior:smooth;scroll-padding-top:92px}body{margin:0;background:var(--bg);color:var(--text);font:14px/1.55 Inter,ui-sans-serif,system-ui,"Segoe UI",Arial,sans-serif}button,input,textarea{font:inherit}button{cursor:pointer}
.shell{min-height:100vh}.topbar{height:70px;position:sticky;top:0;z-index:20;display:flex;align-items:center;justify-content:space-between;padding:0 28px;background:var(--side);border-bottom:1px solid var(--line)}.brand{display:flex;align-items:center;gap:12px}.logo{width:39px;height:39px;border-radius:12px;display:grid;place-items:center;background:#1b78921c;border:1px solid #49d9e766;color:var(--accent);font-weight:900;letter-spacing:-1px}.brand-name{font-size:15px;font-weight:900;letter-spacing:2px}.brand-sub{font-size:9px;color:var(--muted);letter-spacing:1.7px}.top-actions{display:flex;align-items:center;gap:10px}.online{display:flex;align-items:center;gap:8px;color:var(--green);font-size:10px;font-weight:800;letter-spacing:1px}.online i{width:7px;height:7px;border-radius:50%;background:var(--green);box-shadow:0 0 12px var(--green)}.btn{border:1px solid var(--line);border-radius:9px;background:var(--panel);color:var(--text);padding:9px 13px;font-size:12px;text-decoration:none}.btn:hover{border-color:var(--accent);color:var(--accent)}.layout{display:grid;grid-template-columns:250px minmax(0,1fr);min-height:calc(100vh - 70px)}.sidebar{position:sticky;top:70px;height:calc(100vh - 70px);overflow:auto;background:var(--side);border-right:1px solid var(--line);padding:22px 15px}.side-label{margin:14px 10px 9px;color:var(--muted);font-size:9px;font-weight:800;letter-spacing:1.8px}.nav{width:100%;display:flex;align-items:center;gap:10px;text-align:left;border:1px solid transparent;border-radius:9px;background:transparent;color:var(--muted);padding:10px 11px;margin:3px 0;font-size:12px}.nav:hover,.nav.active{background:#168b9c13;border-color:#36b9c433;color:var(--accent)}.nav-count{margin-left:auto;font-size:10px;opacity:.75}.nav-symbol{display:inline-grid;place-items:center;min-width:30px;height:23px;padding:0 5px;border:1px solid var(--line);border-radius:6px;background:var(--panel);color:var(--accent);font-size:8px;font-weight:900;letter-spacing:.4px}.group-icon{font-size:9px;font-weight:900;letter-spacing:.3px}.endpoint-head{min-height:66px}.side-note{margin:28px 4px 0;padding:14px;border:1px solid var(--line);border-radius:12px;background:var(--panel)}.side-note strong{font-size:11px}.side-note p{margin:6px 0 0;color:var(--muted);font-size:10px}.main{min-width:0;padding:30px clamp(18px,3vw,44px) 60px;max-width:1500px;width:100%;margin:auto}.eyebrow{color:var(--accent);font-size:10px;font-weight:800;letter-spacing:2px}.hero{display:flex;justify-content:space-between;align-items:flex-end;gap:20px;margin:12px 0 25px}.hero h1{font-size:clamp(28px,4vw,42px);letter-spacing:-1.7px;line-height:1.1;margin:0 0 9px}.hero p{color:var(--muted);margin:0;max-width:680px;font-size:13px}.version{padding:10px 14px;border:1px solid var(--line);border-radius:10px;background:var(--panel);white-space:nowrap}.version small{display:block;color:var(--muted);font-size:9px;letter-spacing:1px}.version strong{color:var(--accent);font-size:13px}.stats{display:grid;grid-template-columns:repeat(4,minmax(0,1fr));gap:12px;margin:25px 0}.stat{padding:16px;border:1px solid var(--line);border-radius:13px;background:var(--panel);box-shadow:var(--shadow)}.stat span{display:block;color:var(--muted);font-size:9px;letter-spacing:1.2px;font-weight:700}.stat strong{display:block;font-size:25px;margin-top:4px}.stat strong.cyan{color:var(--accent)}.stat strong.green{color:var(--green)}.toolbar{display:flex;align-items:center;gap:10px;margin:26px 0 20px;flex-wrap:wrap}.search{flex:1;min-width:220px;padding:12px 14px;border:1px solid var(--line);border-radius:10px;background:var(--panel);color:var(--text);outline:none}.search:focus,.token:focus,.request-editor:focus{border-color:var(--accent);box-shadow:0 0 0 3px #26aabd20}.filter{padding:10px 13px;border:1px solid var(--line);border-radius:9px;background:var(--panel);color:var(--text);font-size:11px}.section{margin:28px 0 12px;display:flex;align-items:center;justify-content:space-between;gap:12px}.section h2{margin:0;font-size:14px;letter-spacing:.5px}.section span{color:var(--muted);font-size:10px}.group{margin:20px 0 28px;scroll-margin-top:90px}.group-head{display:flex;align-items:center;gap:12px;margin-bottom:12px}.group-icon{width:34px;height:34px;display:grid;place-items:center;border:1px solid var(--line);border-radius:10px;background:var(--panel);color:var(--accent)}.group-head h3{font-size:14px;margin:0}.group-head small{display:block;color:var(--muted);font-size:10px}.endpoint{border:1px solid var(--line);border-radius:12px;background:var(--panel);margin:9px 0;overflow:hidden;transition:border-color .15s}.endpoint:hover{border-color:#5de1ed66}.endpoint-head{width:100%;display:grid;grid-template-columns:68px minmax(140px,1fr) minmax(180px,auto) 24px;align-items:center;gap:12px;padding:13px 15px;border:0;background:transparent;color:var(--text);text-align:left}.method{display:inline-flex;justify-content:center;align-items:center;min-width:58px;padding:5px 8px;border-radius:6px;font-size:9px;font-weight:900;letter-spacing:.6px}.GET{color:#47d6a5;background:#15976b1c}.POST{color:#69b9ff;background:#258be51c}.PATCH{color:#ffbd70;background:#d78a251c}.PUT{color:#c5a0ff;background:#8b5de51c}.DELETE{color:#ff8290;background:#dc40501c}.path{font:12px/1.4 ui-monospace,SFMono-Regular,Consolas,monospace;overflow-wrap:anywhere}.opname{display:block;color:var(--muted);font-size:10px;margin-top:3px}.summary{color:var(--muted);font-size:11px;text-align:right}.chevron{color:var(--muted);font-size:15px}.endpoint-body{display:none;border-top:1px solid var(--line);padding:18px}.endpoint.open .endpoint-body{display:block}.endpoint.open .chevron{transform:rotate(180deg)}.detail{color:var(--muted);font-size:12px;margin:0 0 16px}.detail strong{color:var(--text)}.detail-grid{display:grid;grid-template-columns:minmax(0,1fr) minmax(280px,.85fr);gap:16px}.subpanel{border:1px solid var(--line);border-radius:10px;padding:14px;background:var(--panel2);min-width:0}.subpanel h4{margin:0 0 11px;font-size:11px;letter-spacing:.7px}.field{margin:10px 0}.field label{display:block;color:var(--muted);font-size:10px;margin-bottom:5px}.field input,.field textarea,.token{width:100%;border:1px solid var(--line);border-radius:8px;padding:10px;background:var(--bg);color:var(--text);outline:none;font:11px ui-monospace,Consolas,monospace}.field textarea{min-height:150px;resize:vertical;line-height:1.5}.execute{border:0;border-radius:8px;background:linear-gradient(110deg,#087f91,#1766a8);color:white;padding:10px 15px;font-weight:800;font-size:11px}.execute:disabled{opacity:.55;cursor:wait}.response{display:none;margin-top:14px}.response.show{display:block}.response-top{display:flex;justify-content:space-between;gap:10px;color:var(--muted);font-size:10px;margin-bottom:8px}.response pre{max-height:330px;overflow:auto;white-space:pre-wrap;overflow-wrap:anywhere;background:#07101d;color:#d7e8fa;border-radius:8px;padding:13px;font:11px/1.6 ui-monospace,Consolas,monospace}.schema-wrap{margin-top:35px}.schema-card{border:1px solid var(--line);border-radius:10px;background:var(--panel);margin:8px 0;overflow:hidden}.schema-toggle{width:100%;text-align:left;padding:13px 15px;background:transparent;color:var(--text);border:0;display:flex;justify-content:space-between}.schema-content{display:none;padding:0 15px 15px;color:var(--muted);font:11px/1.6 ui-monospace,Consolas,monospace;white-space:pre-wrap;overflow-wrap:anywhere}.schema-card.open .schema-content{display:block}.token-panel{margin:24px 0;padding:16px;border:1px solid var(--line);border-radius:12px;background:var(--panel)}.token-panel h3{font-size:12px;margin:0 0 5px}.token-panel p{color:var(--muted);font-size:10px;margin:0 0 10px}.token-row{display:flex;gap:9px}.token{flex:1;min-width:0}.footer{border-top:1px solid var(--line);padding-top:20px;margin-top:40px;color:var(--muted);font-size:9px;letter-spacing:1px;display:flex;justify-content:space-between;gap:10px}.empty{padding:28px;text-align:center;color:var(--muted);border:1px dashed var(--line);border-radius:12px}.hidden{display:none!important}
@media(max-width:900px){.layout{grid-template-columns:205px minmax(0,1fr)}.stats{grid-template-columns:repeat(2,1fr)}.detail-grid{grid-template-columns:1fr}}
@media(max-width:650px){.topbar{height:62px;padding:0 13px}.brand-sub,.online{display:none}.layout{display:block}.sidebar{position:static;height:auto;display:flex;gap:5px;overflow-x:auto;padding:9px;border-right:0;border-bottom:1px solid var(--line)}.side-label,.side-note{display:none}.nav{white-space:nowrap;width:auto;flex:none;margin:0;padding:9px 11px}.main{padding:22px 13px 40px}.hero{align-items:flex-start;flex-direction:column}.version{display:none}.endpoint-head{grid-template-columns:58px minmax(0,1fr) 18px}.summary{display:none}.footer{flex-direction:column}.token-row{flex-direction:column}}

.endpoint-head{column-gap:16px;min-height:68px}
.endpoint-head .path{display:block;line-height:1.55;overflow-wrap:anywhere}
.endpoint-head .opname{display:block;margin-top:5px;line-height:1.45}
.endpoint-head .chevron{justify-self:end;padding-left:8px}
.field label{line-height:1.55}

</style>
</head>
<body>
<div class="shell">
<header class="topbar">
 <div class="brand"><div class="logo">AX</div><div><div class="brand-name">AEGIS X</div><div class="brand-sub">CYBER DEFENSE / API CONTROL CENTER</div></div></div>
 <div class="top-actions"><span class="online"><i></i> API SERVICE</span><button class="btn" id="themeBtn">Light mode</button><a class="btn" href="/">Back to Core</a></div>
</header>
<div class="layout">
<aside class="sidebar">
 <div class="side-label">WORKSPACE</div><button class="nav active" data-scroll="overview">API Overview</button>
 <div class="side-label">API CATEGORIES</div><div id="categoryNav"></div>
 <div class="side-label">DEVELOPER TOOLS</div><button class="nav" data-scroll="authorization"><span class="nav-symbol">KEY</span>Authorization</button><button class="nav" data-scroll="schemas"><span class="nav-symbol">DATA</span>Schemas</button>
 <div class="side-note"><strong>SECURE API WORKSPACE</strong><p>Protected operations require a valid bearer access token. Requests are sent to this AEGIS X backend.</p></div>
</aside>
<main class="main">
 <div class="eyebrow">DEVELOPER OPERATIONS / API MANAGEMENT</div>
 <section class="hero" id="overview"><div><h1>API Control Center</h1><p>A unified workspace to explore, authorize, execute and inspect AEGIS X security operations.</p></div><div class="version"><small>OPENAPI SPECIFICATION</small><strong id="specVersion">Loadingâ€¦</strong></div></section>
 <section class="stats"><div class="stat"><span>API OPERATIONS</span><strong class="cyan" id="opCount">&mdash;</strong></div><div class="stat"><span>CATEGORIES</span><strong id="tagCount">&mdash;</strong></div><div class="stat"><span>HTTP METHODS</span><strong id="methodCount">&mdash;</strong></div><div class="stat"><span>SCHEMAS</span><strong class="green" id="schemaCount">&mdash;</strong></div></section>
 <section class="token-panel" id="authorization"><h3>Bearer Authorization</h3><p>Paste the access token returned by POST /api/auth/login. It is kept in this browser tab only.</p><div class="token-row"><input class="token" id="tokenInput" type="password" placeholder="Paste access token (without 'Bearer ')"><button class="btn" id="saveToken">Save token</button><button class="btn" id="clearToken">Clear</button></div><div id="tokenState" style="font-size:10px;color:var(--muted);margin-top:8px">No token saved</div></section>
 <div class="section"><h2>ENDPOINT EXPLORER</h2><span id="endpointHint">Loading live OpenAPI specification</span></div>
 <div class="toolbar"><input class="search" id="search" placeholder="Search endpoint, method, path or description"><select class="filter" id="methodFilter"><option value="">All methods</option><option>GET</option><option>POST</option><option>PATCH</option><option>PUT</option><option>DELETE</option></select></div>
 <div id="endpointGroups"><div class="empty">Loading API specificationâ€¦</div></div>
 <section class="schema-wrap" id="schemas"><div class="section"><h2>DATA SCHEMAS</h2><span>Models defined in OpenAPI</span></div><div id="schemaList"></div></section>
 <footer class="footer"><span>AEGIS X &middot; CYBER DEFENSE PLATFORM</span><span>LIVE SPECIFICATION &middot; LOCAL BACKEND</span></footer>
</main>
</div>
</div>
<script>
(()=>{
"use strict";
const $=id=>document.getElementById(id);
const methods=["get","post","put","patch","delete","options","head","trace"];
let spec=null,operations=[];
let token="";
try{token=sessionStorage.getItem("aegis_api_bearer")||""}catch(e){}
$("tokenInput").value=token;
$("tokenState").textContent=token?"Bearer token loaded for this tab":"No token saved";
$("themeBtn").textContent="Light mode";
try{if(localStorage.getItem("aegis_api_theme")==="light")document.documentElement.classList.add("light")}catch(e){}
function paintTheme(){$("themeBtn").textContent=document.documentElement.classList.contains("light")?"Dark mode":"Light mode"}
paintTheme();
$("themeBtn").addEventListener("click",()=>{document.documentElement.classList.toggle("light");try{localStorage.setItem("aegis_api_theme",document.documentElement.classList.contains("light")?"light":"dark")}catch(e){}paintTheme()});
$("saveToken").addEventListener("click",()=>{token=$("tokenInput").value.trim();try{sessionStorage.setItem("aegis_api_bearer",token)}catch(e){}$("tokenState").textContent=token?"Bearer token saved for this tab":"No token saved"});
$("clearToken").addEventListener("click",()=>{token="";$("tokenInput").value="";try{sessionStorage.removeItem("aegis_api_bearer")}catch(e){}$("tokenState").textContent="Token cleared"});
function esc(s){return String(s??"").replace(/[&<>"']/g,c=>({"&":"&amp;","<":"&lt;",">":"&gt;",'"':"&quot;","'":"&#39;"}[c]))}
function sample(schema,depth=0){if(!schema||depth>5)return {};if(schema.example!==undefined)return schema.example;if(schema.default!==undefined)return schema.default;if(schema.enum)return schema.enum[0];if(schema.type==="array")return [sample(schema.items,depth+1)];if(schema.type==="object"||schema.properties){const o={};Object.entries(schema.properties||{}).forEach(([k,v])=>o[k]=sample(v,depth+1));return o}if(schema.type==="integer"||schema.type==="number")return 0;if(schema.type==="boolean")return true;if(schema.type==="string"){if(schema.format==="date-time")return new Date().toISOString();if(schema.format==="email")return "user@example.com";return "string"}return {}}
function resolveRef(ref){if(!ref||!spec)return null;return ref.split("/").slice(1).reduce((o,k)=>o?.[k.replace(/~1/g,"/").replace(/~0/g,"~")],spec)}
function schemaFor(schema){if(!schema)return {};if(schema.$ref)return resolveRef(schema.$ref)||{};if(schema.allOf)return Object.assign({},...schema.allOf.map(schemaFor));return schema}
function getRequestSchema(op){const content=op.requestBody?.content||{};const mime=Object.keys(content).find(x=>x.includes("json"))||Object.keys(content)[0];return mime?{mime,schema:content[mime].schema||{}}:null}
function operationList(){operations=[];Object.entries(spec.paths||{}).forEach(([path,item])=>Object.entries(item||{}).forEach(([method,op])=>{if(methods.includes(method.toLowerCase()))operations.push({path,method:method.toUpperCase(),op,tag:(op.tags||["General"])[0]})}));}
function render(){
const grouped={};operations.forEach(x=>(grouped[x.tag]??=[]).push(x));
$("categoryNav").innerHTML=Object.entries(grouped).map(([tag,items],i)=>`<button class="nav" data-group="${esc(tag)}"><span class="nav-symbol">API</span>${esc(tag)}<span class="nav-count">${items.length}</span></button>`).join("");
$("categoryNav").querySelectorAll("[data-group]").forEach(b=>b.addEventListener("click",()=>{document.getElementById("group-"+b.dataset.group)?.scrollIntoView({behavior:"smooth"});setActive(b)}));
$("endpointGroups").innerHTML=Object.entries(grouped).map(([tag,items])=>`<section class="group" id="group-${esc(tag)}"><div class="group-head"><div class="group-icon">API</div><div><h3>${esc(tag)}</h3><small>${items.length} registered operation${items.length===1?"":"s"}</small></div></div>${items.map((x,i)=>endpointCard(x,tag+"-"+i)).join("")}</section>`).join("")||'<div class="empty">No API operations found in the OpenAPI document.</div>';
$("endpointGroups").querySelectorAll(".endpoint-head").forEach(b=>b.addEventListener("click",()=>b.closest(".endpoint").classList.toggle("open")));
$("endpointGroups").querySelectorAll("[data-execute]").forEach(b=>b.addEventListener("click",e=>{e.stopPropagation();execute(b.dataset.execute)}));
$("endpointGroups").querySelectorAll("[data-copy]").forEach(b=>b.addEventListener("click",e=>{e.stopPropagation();navigator.clipboard?.writeText(b.dataset.copy).then(()=>{b.textContent="Copied"})}));
filterEndpoints();
}
function endpointCard(x,id){
const op=x.op,request=getRequestSchema(op),params=op.parameters||[],body=request?JSON.stringify(sample(schemaFor(request.schema)),null,2):"";
const queryParams=params.filter(p=>p.in==="query"),pathParams=params.filter(p=>p.in==="path");
const paramFields=[...pathParams,...queryParams].map((p,i)=>`<div class="field"><label>${esc(p.name)} &middot; ${esc(p.in)} ${p.required?"&middot; REQUIRED":""}</label><input data-param="${i}" data-name="${esc(p.name)}" data-in="${esc(p.in)}" placeholder="${esc(p.description||p.name)}" value="${p.example!==undefined?esc(p.example):""}"></div>`).join("");
return `<article class="endpoint" data-method="${x.method}" data-search="${esc((x.path+" "+x.method+" "+(op.summary||"")+" "+(op.description||"")+" "+x.tag).toLowerCase())}"><button class="endpoint-head"><span class="method ${x.method}">${x.method}</span><span><span class="path">${esc(x.path)}</span><span class="opname">${esc(op.summary||op.operationId||"API operation")}</span></span><span class="summary">${esc(op.description||"")}</span><span class="chevron">v</span></button><div class="endpoint-body"><p class="detail">${esc(op.description||"No description provided.")}</p><div class="detail-grid"><div class="subpanel"><h4>REQUEST CONFIGURATION</h4>${paramFields||'<div class="detail">No path or query parameters.</div>'}${request?`<div class="field"><label>REQUEST BODY &middot; ${esc(request.mime)}</label><textarea class="request-editor" spellcheck="false">${esc(body)}</textarea></div>`:""}<button class="execute" data-execute="${esc(id)}">Run API request</button><div class="response" id="response-${esc(id)}"><div class="response-top"><strong>RESPONSE</strong><span class="response-meta"></span></div><pre></pre></div></div><div class="subpanel"><h4>OPERATION DETAILS</h4><div class="field"><label>OPERATION ID</label><div class="path">${esc(op.operationId||"Not specified")}</div></div><div class="field"><label>SECURITY</label><div class="detail">${op.security?.length?"Bearer / configured security scheme":"No operation-level security requirement declared"}</div></div><div class="field"><label>DOCUMENTED RESPONSES</label>${Object.entries(op.responses||{}).map(([code,r])=>`<div class="detail"><strong>${esc(code)}</strong> &mdash; ${esc(r.description||"Response")}</div>`).join("")||'<div class="detail">No response definitions.</div>'}</div><div class="field"><label>REQUEST PATH</label><div class="path">${esc(x.method)} ${esc(x.path)}</div></div></div></div></div></article>`;
}
function setActive(btn){document.querySelectorAll(".sidebar .nav").forEach(n=>n.classList.remove("active"));btn.classList.add("active")}
document.querySelectorAll(".sidebar [data-scroll]").forEach(b=>b.addEventListener("click",()=>{document.getElementById(b.dataset.scroll)?.scrollIntoView({behavior:"smooth"});setActive(b)}));
async function execute(id){
const card=[...document.querySelectorAll(".endpoint")].find(c=>c.querySelector(`[data-execute="${CSS.escape(id)}"]`));if(!card)return;
const x=operations.find((o,i)=>o.tag+"-"+(operations.filter(y=>y.tag===o.tag).indexOf(o))===id)||null;
const button=card.querySelector("[data-execute]");const response=card.querySelector(".response");const pre=response.querySelector("pre");const meta=response.querySelector(".response-meta");
const allCards=[...document.querySelectorAll(".endpoint")];const cardIndex=allCards.indexOf(card);
const opRef=card.dataset.search;const operation=operations.find(o=>(o.path+" "+o.method+" "+(o.op.summary||"")+" "+(o.op.description||"")+" "+o.tag).toLowerCase()===opRef);
const chosen=operation||operations[cardIndex];
if(!chosen)return;
let url=chosen.path;const query=new URLSearchParams();
card.querySelectorAll("[data-param]").forEach(input=>{const value=input.value.trim();if(input.dataset.in==="path")url=url.replace("{"+input.dataset.name+"}",encodeURIComponent(value));else if(input.dataset.in==="query"&&value)query.set(input.dataset.name,value)});
if(query.toString())url+="?"+query.toString();
const headers={"Accept":"application/json"};if(token)headers.Authorization="Bearer "+token;
const req=getRequestSchema(chosen.op);let body;
if(req){headers["Content-Type"]=req.mime;try{body=JSON.stringify(JSON.parse(card.querySelector(".request-editor").value))}catch(e){response.classList.add("show");meta.textContent="Invalid JSON";pre.textContent=e.message;return}}
button.disabled=true;button.textContent="Sendingâ€¦";response.classList.add("show");meta.textContent="Request in progress";pre.textContent="";
try{const res=await fetch(url,{method:chosen.method,headers,body});const text=await res.text();let formatted=text;try{formatted=JSON.stringify(JSON.parse(text),null,2)}catch(e){}meta.textContent=`HTTP ${res.status} ${res.statusText} &middot; ${res.headers.get("content-type")||"unknown content type"}`;pre.textContent=formatted}catch(e){meta.textContent="NETWORK ERROR";pre.textContent=String(e)+"\nCheck that the AEGIS X backend is running and the browser can reach this endpoint."}finally{button.disabled=false;button.textContent="RUN Run API request"}
}
function filterEndpoints(){const q=$("search").value.toLowerCase().trim(),m=$("methodFilter").value;let visible=0;document.querySelectorAll(".endpoint").forEach(c=>{const show=(!q||c.dataset.search.includes(q))&&(!m||c.dataset.method===m);c.classList.toggle("hidden",!show);if(show)visible++});document.querySelectorAll(".group").forEach(g=>g.classList.toggle("hidden",![...g.querySelectorAll(".endpoint")].some(c=>!c.classList.contains("hidden"))));$("endpointHint").textContent=`${visible} of ${operations.length} operations shown`}
$("search").addEventListener("input",filterEndpoints);$("methodFilter").addEventListener("change",filterEndpoints);
function renderSchemas(){const schemas=spec.components?.schemas||{};$("schemaCount").textContent=Object.keys(schemas).length;$("schemaList").innerHTML=Object.entries(schemas).map(([name,s])=>`<div class="schema-card"><button class="schema-toggle"><strong>${esc(name)}</strong><span>Expand +</span></button><div class="schema-content">${esc(JSON.stringify(s,null,2))}</div></div>`).join("")||'<div class="empty">No schemas are defined.</div>';$("schemaList").querySelectorAll(".schema-toggle").forEach(b=>b.addEventListener("click",()=>b.parentElement.classList.toggle("open")))}
async function init(){try{const res=await fetch("/openapi.json",{headers:{Accept:"application/json"}});if(!res.ok)throw new Error("OpenAPI endpoint returned HTTP "+res.status);spec=await res.json();operationList();$("specVersion").textContent=spec.openapi||spec.swagger||"Available";$("opCount").textContent=operations.length;$("tagCount").textContent=(spec.tags||[]).length||new Set(operations.map(o=>o.tag)).size;$("methodCount").textContent=new Set(operations.map(o=>o.method)).size;render();renderSchemas()}catch(e){$("endpointGroups").innerHTML=`<div class="empty">Could not load /openapi.json<br>${esc(e.message)}</div>`;$("endpointHint").textContent="Specification unavailable"}}
init();
})();
</script>
</body>
</html>
"""


@app.middleware("http")
async def _aegis_full_swagger_redesign(request, call_next):
    if request.method == "GET" and request.url.path.rstrip("/") == "/docs":
        return _AEGIS_SwaggerHTMLResponse(_AEGIS_SWAGGER_PAGE)
    return await call_next(request)
# === END AEGIS X FULL SWAGGER UI REDESIGN ===
