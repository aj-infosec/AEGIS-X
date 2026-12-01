import { useCallback, useEffect, useState, type FormEvent } from "react";
import axios from "axios";
import api, { getApiBaseUrl, setApiBaseUrl } from "./api";
import {
  Activity, AlertTriangle, Bell, Boxes, CheckCircle2, Clock3,
  FileText, LayoutDashboard, RefreshCw, Server, ShieldCheck,
  Wifi, WifiOff, Sun, Moon, Settings, Plus, HeartPulse, Search, X, Eye, EyeOff, ArrowRight
} from "lucide-react";
import {
  PieChart, Pie, Cell, Tooltip, ResponsiveContainer
} from "recharts";
import "./App.css";

interface LoginResponse {
  access_token: string;
  token_type: string;
  expires_in: number;
}
interface DashboardData {
  security_status: string;
  assets: { total: number; online: number; offline: number; unknown: number };
  alerts: { total: number; open: number; resolved: number; critical: number; high: number };
  incidents: { total: number; open: number; investigating: number; resolved: number };
}
interface Asset {
  id: number; hostname: string; ip_address: string;
  operating_system: string | null; status: string; last_seen: string | null;
}
interface Alert {
  id: number; asset_id: number; title: string; description: string;
  severity: string; status: string; created_at: string; resolved_at: string | null;
}
interface Incident {
  id: number; alert_id: number; title: string; description: string;
  severity: string; status: string; created_at: string; resolved_at: string | null;
}
type Page = "Dashboard" | "Assets" | "Security Alerts" | "Incidents" | "Settings";
type ThemeChoice = "dark" | "light" | "midnight" | "emerald" | "ocean" | "system";

function App() {
    const [token, setToken] = useState<string | null>(
    () => sessionStorage.getItem("aegis_access_token")
  );
  const [theme, setTheme] = useState<ThemeChoice>(() => {
    const saved = localStorage.getItem("aegis_theme");
    return ["dark", "light", "midnight", "emerald", "ocean", "system"].includes(saved ?? "")
      ? saved as ThemeChoice : "dark";
  });
  const [systemPrefersDark, setSystemPrefersDark] = useState<boolean>(() =>
    window.matchMedia?.("(prefers-color-scheme: dark)").matches ?? true
  );
  const [customAccent, setCustomAccent] = useState<string>(() => {
    const saved = localStorage.getItem("aegis_custom_accent");
    return saved && /^#[0-9a-fA-F]{6}$/.test(saved) ? saved : "#55b8ff";
  });
  const [customAccentDraft, setCustomAccentDraft] = useState<string>(() => {
    const saved = localStorage.getItem("aegis_custom_accent");
    return saved && /^#[0-9a-fA-F]{6}$/.test(saved) ? saved : "#55b8ff";
  });
  const effectiveTheme = theme === "system" ? (systemPrefersDark ? "dark" : "light") : theme;
  const themeBaseClass = effectiveTheme === "light" ? "light" : "dark";
  const applyThemeChoice = (nextTheme: ThemeChoice) => {
    localStorage.setItem("aegis_theme", nextTheme);
    setTheme(nextTheme);
  };
  useEffect(() => {
    const media = window.matchMedia("(prefers-color-scheme: dark)");
    const update = (event: MediaQueryListEvent) => setSystemPrefersDark(event.matches);
    setSystemPrefersDark(media.matches);
    media.addEventListener?.("change", update);
    return () => media.removeEventListener?.("change", update);
  }, []);
  const saveCustomAccent = () => {
    if (!/^#[0-9a-fA-F]{6}$/.test(customAccentDraft)) {
      showNotice("Enter a valid 6-digit HEX color.");
      return;
    }
    localStorage.setItem("aegis_custom_accent", customAccentDraft);
    setCustomAccent(customAccentDraft);
    showNotice("Custom accent color applied.");
  };const [loginUsername, setLoginUsername] = useState("");
  const [loginPassword, setLoginPassword] = useState("");
  const [loginError, setLoginError] = useState("");
  const [loginLoading, setLoginLoading] = useState(false);
  const [passwordVisible, setPasswordVisible] = useState(false);
  const [page, setPage] = useState<Page>("Dashboard");
  const [refreshSeconds, setRefreshSeconds] = useState<number>(() => {
    const saved = Number(localStorage.getItem("aegis_refresh_seconds"));
    return [5, 10, 15, 30, 60].includes(saved) ? saved : 15;
  });
  const [refreshDraft, setRefreshDraft] = useState<number>(() => {
    const saved = Number(localStorage.getItem("aegis_refresh_seconds"));
    return [5, 10, 15, 30, 60].includes(saved) ? saved : 15;
  });
  const [apiEndpoint, setApiEndpoint] = useState<string>(getApiBaseUrl());
  const [apiEndpointDraft, setApiEndpointDraft] = useState<string>(getApiBaseUrl());
  const [apiConnectionStatus, setApiConnectionStatus] = useState<"unknown" | "testing" | "connected" | "failed">("unknown");
  const [apiConnectionMessage, setApiConnectionMessage] = useState("");
  const [settingsSaving, setSettingsSaving] = useState(false);
  const [data, setData] = useState<DashboardData | null>(null);
  const [assets, setAssets] = useState<Asset[]>([]);
  const [alerts, setAlerts] = useState<Alert[]>([]);
  const [incidents, setIncidents] = useState<Incident[]>([]);
  const [loading, setLoading] = useState(true);
  const [pageLoading, setPageLoading] = useState(false);
  const [error, setError] = useState("");
  const [notice, setNotice] = useState("");
  const [lastUpdated, setLastUpdated] = useState<Date | null>(null);
  const [search, setSearch] = useState("");
  const [assetForm, setAssetForm] = useState({ hostname: "", ip_address: "", operating_system: "" });
    const handleLogin = async (event: FormEvent<HTMLFormElement>) => {
    event.preventDefault();
    setLoginError("");
    setLoginLoading(true);

    try {
      const response = await api.post<LoginResponse>(
        "/api/auth/login",
        {
          username: loginUsername,
          password: loginPassword
        }
      );

      sessionStorage.setItem(
        "aegis_access_token",
        response.data.access_token
      );

      setToken(response.data.access_token);
      setLoginPassword("");
    } catch (err) {
      const message = axios.isAxiosError(err)
        ? String(err.response?.data?.detail ?? "Login failed")
        : "Login failed";

      setLoginError(message);
    } finally {
      setLoginLoading(false);
    }
  };

  const handleLogout = () => {
    sessionStorage.removeItem("aegis_access_token");
    setToken(null);
    setData(null);
    setAssets([]);
    setAlerts([]);
    setIncidents([]);
    setLoginUsername("");
    setLoginPassword("");
    setError("");
    setPage("Dashboard");
  };
  const fetchDashboard = useCallback(async () => {
    try {
      setError("");
      const response = await api.get<DashboardData>("/api/dashboard", { timeout: 10000 });
      setData(response.data);
      setLastUpdated(new Date());
    } catch (err) {
      const message = axios.isAxiosError(err)
        ? err.response
          ? `HTTP ${err.response.status}: ${String(err.response.data?.detail ?? err.message)}`
          : `Network Error: ${err.message}`
        : "Unexpected dashboard error";

      console.error("Dashboard API error:", err);
      setError(message);
    } finally {
      setLoading(false);
    }
  }, []);

  const fetchAssets = useCallback(async () => {
    const response = await api.get<{ total_assets: number; assets: Asset[] }>("/api/assets/");
    setAssets(response.data.assets);
  }, []);
  const fetchAlerts = useCallback(async () => {
    const response = await api.get<{ total_alerts: number; alerts: Alert[] }>("/api/alerts/");
    setAlerts(response.data.alerts);
  }, []);
  const fetchIncidents = useCallback(async () => {
    const response = await api.get<{ total_incidents: number; incidents: Incident[] }>("/api/incidents/");
    setIncidents(response.data.incidents);
  }, []);

  const refreshCurrentPage = useCallback(async () => {
    setPageLoading(true);
    setError("");
    try {
      if (page === "Dashboard") await fetchDashboard();
      if (page === "Assets") await fetchAssets();
      if (page === "Security Alerts") await fetchAlerts();
      if (page === "Incidents") await fetchIncidents();
    } catch (err) {
      const message = axios.isAxiosError(err) ? String(err.response?.data?.detail ?? err.message) : "Request failed";
      setError(`Could not load ${page.toLowerCase()}: ${message}`);
    } finally {
      setPageLoading(false);
    }
  }, [page, fetchDashboard, fetchAssets, fetchAlerts, fetchIncidents]);

 useEffect(() => {
    if (!token) {
      setLoading(false);
      return;
    }

    void fetchDashboard();

    const interval = window.setInterval(
      () => void fetchDashboard(),
      refreshSeconds * 1000
    );

    return () => window.clearInterval(interval);
}, [fetchDashboard, token, refreshSeconds]);

useEffect(() => {
    if (!token) return;

    if (page !== "Dashboard" && page !== "Settings") {
      void refreshCurrentPage();
    }
}, [page, refreshCurrentPage, token]);
  const normalizeApiEndpoint = (value: string) => {
    const trimmed = value.trim().replace(/\/+$/, "");
    const parsed = new URL(trimmed);
    if (!["http:", "https:"].includes(parsed.protocol) || parsed.username || parsed.password) {
      throw new Error("Enter a valid HTTP or HTTPS API root URL.");
    }
    if (parsed.pathname !== "/" || parsed.search || parsed.hash) {
      throw new Error("Enter the API root only, without a path, query or fragment.");
    }
    return parsed.origin;
  };

  const testApiConnection = async () => {
    setApiConnectionStatus("testing");
    setApiConnectionMessage("");
    try {
      const endpoint = normalizeApiEndpoint(apiEndpointDraft);
      const response = await axios.get(`${endpoint}/api/health`, { timeout: 7000 });
      if (response.status >= 200 && response.status < 300) {
        setApiEndpointDraft(endpoint);
        setApiConnectionStatus("connected");
        setApiConnectionMessage("Connection successful. You can now save this endpoint.");
      } else {
        throw new Error(`Health check returned HTTP ${response.status}.`);
      }
    } catch (err) {
      setApiConnectionStatus("failed");
      setApiConnectionMessage(
        axios.isAxiosError(err)
          ? `Connection failed: ${err.response ? `HTTP ${err.response.status}` : err.message}`
          : err instanceof Error ? err.message : "Connection test failed."
      );
    }
  };

  const saveApiEndpoint = () => {
    if (apiConnectionStatus !== "connected") {
      setApiConnectionMessage("Test the endpoint successfully before saving.");
      return;
    }
    try {
      const endpoint = normalizeApiEndpoint(apiEndpointDraft);
      if (endpoint !== apiEndpoint && !window.confirm(
        "You are changing the backend host. Your AEGIS X authentication token will be sent to this endpoint on future API requests. Continue only if you trust this server."
      )) {
        return;
      }
      setSettingsSaving(true);
      setApiBaseUrl(endpoint);
      setApiEndpoint(endpoint);
      setApiEndpointDraft(endpoint);
      setSettingsSaving(false);
      showNotice("API endpoint saved and applied.");
      setApiConnectionMessage("Saved. New API requests will use this endpoint.");
    } catch (err) {
      setSettingsSaving(false);
      setApiConnectionStatus("failed");
      setApiConnectionMessage(err instanceof Error ? err.message : "Could not save endpoint.");
    }
  };

  const saveRefreshInterval = () => {
    localStorage.setItem("aegis_refresh_seconds", String(refreshDraft));
    setRefreshSeconds(refreshDraft);
    showNotice(`Dashboard refresh interval set to ${refreshDraft} seconds.`);
  };

  const resetSettings = () => {
    const defaultEndpoint = "http://127.0.0.1:8001";
    setRefreshDraft(15);
    setRefreshSeconds(15);
    localStorage.setItem("aegis_refresh_seconds", "15");
    setApiEndpointDraft(defaultEndpoint);
    setApiConnectionStatus("unknown");
    setApiConnectionMessage("Defaults restored in the form. Test and save the API endpoint to apply it.");
    showNotice("Refresh interval reset to 15 seconds. Test and save the default API endpoint if needed.");
  };

  const showNotice = (message: string) => {
    setNotice(message);
    window.setTimeout(() => setNotice(""), 3500);
  };

  const registerAsset = async (event: FormEvent<HTMLFormElement>) => {
    event.preventDefault();
    try {
      await api.post("/api/assets/", null, { params: assetForm });
      setAssetForm({ hostname: "", ip_address: "", operating_system: "" });
      showNotice("Asset registered successfully.");
      await Promise.all([fetchAssets(), fetchDashboard()]);
    } catch (err) {
      const message = axios.isAxiosError(err) ? String(err.response?.data?.detail ?? err.message) : "Registration failed";
      setError(message);
    }
  };

  const updateAssetStatus = async (id: number, status: string) => {
    try {
      await api.patch(`/api/assets/${id}/status`, null, { params: { status } });
      showNotice(`Asset status changed to ${status}.`);
      await Promise.all([fetchAssets(), fetchDashboard()]);
    } catch { setError("Unable to update asset status."); }
  };
  const sendHeartbeat = async (id: number) => {
    try {
      await api.post(`/api/assets/${id}/heartbeat`);
      showNotice("Heartbeat received. Asset is online.");
      await Promise.all([fetchAssets(), fetchAlerts(), fetchDashboard()]);
    } catch { setError("Unable to send heartbeat."); }
  };
  const updateSeverity = async (id: number, severity: string) => {
    try {
      await api.patch(`/api/alerts/${id}/severity`, null, { params: { severity } });
      showNotice("Alert severity updated.");
      await Promise.all([fetchAlerts(), fetchDashboard()]);
    } catch { setError("Unable to update alert severity."); }
  };
  const resolveAlert = async (id: number) => {
    try {
      await api.patch(`/api/alerts/${id}/resolve`);
      showNotice("Alert resolved.");
      await Promise.all([fetchAlerts(), fetchDashboard()]);
    } catch { setError("Unable to resolve alert."); }
  };
  const createIncident = async (alertId: number) => {
    try {
      await api.post(`/api/incidents/from-alert/${alertId}`);
      showNotice("Incident created from alert.");
      await Promise.all([fetchAlerts(), fetchIncidents(), fetchDashboard()]);
    } catch (err) {
      const message = axios.isAxiosError(err) ? String(err.response?.data?.detail ?? err.message) : "Could not create incident";
      setError(message);
    }
  };
  const updateIncidentStatus = async (id: number, status: string) => {
    try {
      await api.patch(`/api/incidents/${id}/status`, null, { params: { status } });
      showNotice("Incident status updated.");
      await Promise.all([fetchIncidents(), fetchDashboard()]);
    } catch { setError("Unable to update incident status."); }
  };

  const assetChart = data ? [
    { name: "Online", value: data.assets.online, color: "#22c55e" },
    { name: "Offline", value: data.assets.offline, color: "#ef4444" },
    { name: "Unknown", value: data.assets.unknown, color: "#64748b" }
  ] : [];

  const navItems: { name: Page; icon: React.ReactNode; count?: number }[] = [
    { name: "Dashboard", icon: <LayoutDashboard size={19} /> },
    { name: "Assets", icon: <Boxes size={19} /> },
    { name: "Security Alerts", icon: <Bell size={19} />, count: data?.alerts.open },
    { name: "Incidents", icon: <FileText size={19} /> }
  ];
 if (!token) {
  return (
    <main className={`login-page theme-${themeBaseClass} theme-palette-${theme}`} style={{ "--ax-accent": customAccent } as React.CSSProperties}>
      <section className="login-card-new">

        <div className="login-brand-new">
          <div className="login-logo-new">
            <ShieldCheck size={29} />
          </div>
          <h1>AEGIS <span>X</span></h1>
          <p>CYBER DEFENSE WORKSPACE</p>
        </div>

        <div className="login-heading-new">
          <h2>Welcome back</h2>
          <p>Sign in to continue to your workspace.</p>
        </div>

        <form onSubmit={handleLogin} className="login-form-new">
          <label>
            Username
            <input
              type="text"
              value={loginUsername}
              onChange={(e) => setLoginUsername(e.target.value)}
              placeholder="Enter your username"
              autoComplete="username"
              required
            />
          </label>

          <label>
            Password
            <div className="login-password-new">
              <input
                type={passwordVisible ? "text" : "password"}
                value={loginPassword}
                onChange={(e) => setLoginPassword(e.target.value)}
                placeholder="Enter your password"
                autoComplete="current-password"
                required
              />
              <button
                type="button"
                onClick={() => setPasswordVisible((visible) => !visible)}
                aria-label={passwordVisible ? "Hide password" : "Show password"}
              >
                {passwordVisible ? <EyeOff size={18} /> : <Eye size={18} />}
              </button>
            </div>
          </label>

          {loginError && (
            <div className="login-error-new">
              <AlertTriangle size={16} />
              <span>{loginError}</span>
            </div>
          )}

          <button
            type="submit"
            className="login-submit-new"
            disabled={loginLoading}
          >
            {loginLoading ? "Signing in..." : "Sign In"}
            {!loginLoading && <ArrowRight size={18} />}
          </button>
        </form>

        <div className="login-footer-new">
          <ShieldCheck size={14} />
          Secure operator access
        </div>

      </section>
    </main>
  );
}
  return (
    <div className={`app-shell theme-${themeBaseClass} theme-palette-${theme}`} style={{ "--ax-accent": customAccent } as React.CSSProperties}>
      <aside className="sidebar">
        <div className="brand">
          <div className="brand-icon"><ShieldCheck size={25} /></div>
          <div><h1>AEGIS <span>X</span></h1><p>CYBER DEFENSE</p></div>
        </div>
        <div className="nav-label">WORKSPACE</div>
        <nav className="navigation">
          {navItems.map(item => (
            <button key={item.name} className={`nav-item ${page === item.name ? "active" : ""}`} onClick={() => { setPage(item.name); setError(""); setSearch(""); }}>
              {item.icon}<span>{item.name}</span>
              {!!item.count && item.count > 0 && <span className="nav-count">{item.count}</span>}
            </button>
          ))}
        </nav>
        <div className="nav-label system-label">SYSTEM</div>
        <button className={`nav-item ${page === "Settings" ? "active" : ""}`} onClick={() => setPage("Settings")}>
          <Settings size={19} /><span>Settings</span>
        </button>
        <div className="sidebar-bottom">
          <div className="sidebar-status"><span className="status-dot"></span><span>Monitoring system</span></div>
          <p>AEGIS X Ã‚Â· Portfolio Edition</p>
        </div>
      </aside>

      <main className="main-content">
        <header className="topbar">
          <div><div className="breadcrumb">WORKSPACE / {page.toUpperCase()}</div><h2>{page === "Security Alerts" ? "Security Alerts" : page === "Dashboard" ? "Security Dashboard" : page}</h2></div>
          <div className="topbar-actions">
            <div className="live-indicator"><span className="status-dot"></span>LIVE MONITORING</div>
            <div className="theme-toggle-wrap">
              <label className="theme-picker-label" aria-label="Choose dashboard theme">
                {effectiveTheme === "light" ? <Sun size={16} /> : <Moon size={16} />}
                <select className="theme-picker-compact" value={theme} onChange={e => applyThemeChoice(e.target.value as ThemeChoice)} aria-label="Dashboard theme">
                  <option value="dark">Dark</option>
                  <option value="light">Light</option>
                  <option value="midnight">Midnight Blue</option>
                  <option value="emerald">Emerald</option>
                  <option value="ocean">Ocean Blue</option>
                  <option value="system">System Default</option>
                </select>
              </label>
            </div>
            <button
  className="logout-button"
  onClick={handleLogout}
  title="Sign out"
>
  <X size={17} />
  Logout
</button>
            <button className="refresh-button" onClick={() => void refreshCurrentPage()} disabled={loading || pageLoading}>
              <RefreshCw size={17} className={loading || pageLoading ? "spin" : ""} /> Refresh
            </button>
          </div>
        </header>

        {error && <div className="error-banner"><AlertTriangle size={19} /><span>{error}</span><button onClick={() => void refreshCurrentPage()}>Retry</button></div>}
        {notice && <div className="success-banner"><CheckCircle2 size={18} /><span>{notice}</span><button onClick={() => setNotice("")}><X size={16} /></button></div>}

        {page === "Dashboard" && (
          <>
            <section className="welcome-row">
              <div><h3>Security Overview</h3><p>Monitor your infrastructure and security events.</p></div>
              <div className="updated-time"><Clock3 size={15} />{lastUpdated ? `Updated ${lastUpdated.toLocaleTimeString()}` : "Waiting for data"}</div>
            </section>
            <section className="stats-grid">
              <StatCard title="Total Assets" value={data?.assets.total} icon={<Server size={21} />} color="blue" detail="Registered assets" />
              <StatCard title="Online Assets" value={data?.assets.online} icon={<Wifi size={21} />} color="green" detail="Currently active" />
              <StatCard title="Offline Assets" value={data?.assets.offline} icon={<WifiOff size={21} />} color="red" detail="Require attention" />
              <StatCard title="Total Alerts" value={data?.alerts.total} icon={<AlertTriangle size={21} />} color="orange" detail="Security events" />
            </section>
            <section className="stats-grid secondary-grid">
              <StatCard title="Open Alerts" value={data?.alerts.open} icon={<Bell size={20} />} color="orange" detail="Awaiting resolution" />
              <StatCard title="Critical Alerts" value={data?.alerts.critical} icon={<AlertTriangle size={20} />} color="red" detail="Critical severity" />
              <StatCard title="Active Incidents" value={data ? data.incidents.open + data.incidents.investigating : undefined} icon={<Activity size={20} />} color="purple" detail="Open and investigating" />
              <StatCard title="Resolved Incidents" value={data?.incidents.resolved} icon={<CheckCircle2 size={20} />} color="green" detail="Successfully resolved" />
            </section>
            <section className="content-grid">
              <div className="panel asset-panel">
                <div className="panel-heading"><div><h3>Asset Distribution</h3><p>Current infrastructure status</p></div><Server size={19} /></div>
                <div className="chart-area">
                  {data && data.assets.total > 0 ? <>
                    <ResponsiveContainer width="100%" height={220}>
                      <PieChart><Pie data={assetChart} dataKey="value" nameKey="name" cx="50%" cy="50%" innerRadius={62} outerRadius={88} paddingAngle={4} stroke="none">
                        {assetChart.map(item => <Cell key={item.name} fill={item.color} />)}
                      </Pie><Tooltip contentStyle={{ background: "var(--ax-panel)", border: "1px solid var(--ax-line)", borderRadius: "8px", color: "var(--ax-text)" }} /></PieChart>
                    </ResponsiveContainer>
                    <div className="chart-center"><strong>{data.assets.total}</strong><span>Total Assets</span></div>
                  </> : <div className="empty-chart">{loading ? "Loading asset data..." : "No asset data available"}</div>}
                </div>
                <div className="chart-legend">{assetChart.map(item => <div className="legend-item" key={item.name}><span style={{ background: item.color }}></span>{item.name}<strong>{item.value}</strong></div>)}</div>
              </div>
              <div className="panel summary-panel">
                <div className="panel-heading"><div><h3>Security Summary</h3><p>Current system status</p></div><ShieldCheck size={20} /></div>
                <div className="security-status"><div className="security-icon"><ShieldCheck size={25} /></div><div><span>Security Status</span><strong>{data?.security_status ?? (loading ? "Loading" : "Unavailable")}</strong></div></div>
                <div className="summary-row"><span>Resolved Alerts</span><strong>{data?.alerts.resolved ?? "Ã¢â‚¬â€"}</strong></div>
                <div className="summary-row"><span>High Severity Alerts</span><strong>{data?.alerts.high ?? "Ã¢â‚¬â€"}</strong></div>
                <div className="summary-row"><span>Total Incidents</span><strong>{data?.incidents.total ?? "Ã¢â‚¬â€"}</strong></div>
                <div className="summary-row"><span>Unknown Assets</span><strong>{data?.assets.unknown ?? "Ã¢â‚¬â€"}</strong></div>
              </div>
            </section>
            <footer className="dashboard-footer"><div><ShieldCheck size={15} /> AEGIS X Security Monitoring</div><span>Development / Portfolio Edition</span></footer>
          </>
        )}

        {page === "Assets" && (
          <section className="module-page">
            <div className="module-intro"><div><h3>Asset Inventory</h3><p>Register and monitor infrastructure endpoints.</p></div><span className="module-total">{assets.length} ASSETS</span></div>
            <form className="module-form" onSubmit={registerAsset}>
              <div className="form-heading"><Plus size={18} /><strong>Register New Asset</strong></div>
              <div className="form-grid">
                <label>Hostname<input required maxLength={255} placeholder="e.g. WEB-SERVER-01" value={assetForm.hostname} onChange={e => setAssetForm({ ...assetForm, hostname: e.target.value })} /></label>
                <label>IP Address<input required placeholder="e.g. 192.168.1.10" value={assetForm.ip_address} onChange={e => setAssetForm({ ...assetForm, ip_address: e.target.value })} /></label>
                <label>Operating System<input placeholder="e.g. Ubuntu 24.04" value={assetForm.operating_system} onChange={e => setAssetForm({ ...assetForm, operating_system: e.target.value })} /></label>
                <button className="primary-action" type="submit"><Plus size={17} /> Register Asset</button>
              </div>
            </form>
            <div className="table-toolbar"><div><h3>Registered Assets</h3><p>Endpoint inventory and live status</p></div><div className="search-box"><Search size={16} /><input placeholder="Search assets..." value={search} onChange={e => setSearch(e.target.value)} /></div></div>
            <div className="data-table-wrap"><table className="data-table"><thead><tr><th>Asset</th><th>IP Address</th><th>Operating System</th><th>Status</th><th>Last Seen</th><th>Actions</th></tr></thead><tbody>
              {assets.filter(a => `${a.hostname} ${a.ip_address} ${a.operating_system ?? ""}`.toLowerCase().includes(search.toLowerCase())).map(asset => (
                <tr key={asset.id}><td><strong>{asset.hostname}</strong><small>ID: {asset.id}</small></td><td>{asset.ip_address}</td><td>{asset.operating_system || "Unknown"}</td><td><StatusPill value={asset.status} /></td><td>{formatDate(asset.last_seen)}</td><td><div className="table-actions"><select aria-label={`Set status for ${asset.hostname}`} value={asset.status} onChange={e => void updateAssetStatus(asset.id, e.target.value)}><option value="unknown">Unknown</option><option value="online">Online</option><option value="offline">Offline</option></select><button className="icon-action" title="Send heartbeat" onClick={() => void sendHeartbeat(asset.id)}><HeartPulse size={16} /></button></div></td></tr>
              ))}
              {assets.length === 0 && <EmptyRow colSpan={6} text="No assets registered yet. Use the form above to add your first asset." />}
            </tbody></table></div>
          </section>
        )}

        {page === "Security Alerts" && (
          <section className="module-page">
            <div className="module-intro"><div><h3>Security Event Center</h3><p>Review, prioritize and resolve detected security events.</p></div><span className="module-total">{alerts.filter(a => a.status === "open").length} OPEN</span></div>
            <div className="table-toolbar"><div><h3>Alert Queue</h3><p>{alerts.length} total security events</p></div><div className="search-box"><Search size={16} /><input placeholder="Search alerts..." value={search} onChange={e => setSearch(e.target.value)} /></div></div>
            <div className="data-table-wrap"><table className="data-table"><thead><tr><th>Alert</th><th>Asset ID</th><th>Severity</th><th>Status</th><th>Created</th><th>Actions</th></tr></thead><tbody>
              {alerts.filter(a => `${a.title} ${a.description} ${a.severity} ${a.status}`.toLowerCase().includes(search.toLowerCase())).map(alert => (
                <tr key={alert.id}><td><strong>{alert.title}</strong><small>{alert.description}</small></td><td>#{alert.asset_id}</td><td><select className={`severity-select ${alert.severity}`} aria-label={`Severity for alert ${alert.id}`} value={alert.severity} onChange={e => void updateSeverity(alert.id, e.target.value)}><option value="low">Low</option><option value="medium">Medium</option><option value="high">High</option><option value="critical">Critical</option></select></td><td><StatusPill value={alert.status} /></td><td>{formatDate(alert.created_at)}</td><td><div className="table-actions">{alert.status === "open" ? <><button className="small-action" onClick={() => void resolveAlert(alert.id)}>Resolve</button><button className="small-action secondary-action" onClick={() => void createIncident(alert.id)}>Create incident</button></> : <span className="muted-text">No action</span>}</div></td></tr>
              ))}
              {alerts.length === 0 && <EmptyRow colSpan={6} text="No security alerts found." />}
            </tbody></table></div>
          </section>
        )}

        {page === "Incidents" && (
          <section className="module-page">
            <div className="module-intro"><div><h3>Incident Response</h3><p>Track investigation progress and incident resolution.</p></div><span className="module-total">{incidents.filter(i => i.status !== "resolved").length} ACTIVE</span></div>
            <div className="table-toolbar"><div><h3>Incident Register</h3><p>{incidents.length} total incidents</p></div><div className="search-box"><Search size={16} /><input placeholder="Search incidents..." value={search} onChange={e => setSearch(e.target.value)} /></div></div>
            <div className="data-table-wrap"><table className="data-table"><thead><tr><th>Incident</th><th>Source Alert</th><th>Severity</th><th>Status</th><th>Created</th><th>Update Status</th></tr></thead><tbody>
              {incidents.filter(i => `${i.title} ${i.description} ${i.status} ${i.severity}`.toLowerCase().includes(search.toLowerCase())).map(incident => (
                <tr key={incident.id}><td><strong>{incident.title}</strong><small>{incident.description}</small></td><td>#{incident.alert_id}</td><td><StatusPill value={incident.severity} /></td><td><StatusPill value={incident.status} /></td><td>{formatDate(incident.created_at)}</td><td><select aria-label={`Update incident ${incident.id}`} value={incident.status} onChange={e => void updateIncidentStatus(incident.id, e.target.value)}><option value="open">Open</option><option value="investigating">Investigating</option><option value="resolved">Resolved</option></select></td></tr>
              ))}
              {incidents.length === 0 && <EmptyRow colSpan={6} text="No incidents yet. Create an incident from an alert in Security Alerts." />}
            </tbody></table></div>
          </section>
        )}

        {page === "Settings" && (
          <section className="module-page settings-page">
            <div className="module-intro">
              <div>
                <h3>System Settings</h3>
                <p>Configure dashboard behavior and backend connectivity.</p>
              </div>
              <button className="settings-reset-button" type="button" onClick={resetSettings}>Reset defaults</button>
            </div>

            <div className="settings-section theme-settings-section">
              <div className="settings-section-heading">
                <div className="settings-section-icon"><Sun size={19} /></div>
                <div><h4>Appearance &amp; themes</h4><p>Choose a dashboard theme. Your choice is saved in this browser.</p></div>
              </div>
              <div className="settings-control-row theme-settings-controls">
                <label className="settings-field">
                  <span>Dashboard theme</span>
                  <select value={theme} onChange={e => applyThemeChoice(e.target.value as ThemeChoice)}>
                    <option value="dark">Dark</option>
                    <option value="light">Light</option>
                    <option value="midnight">Midnight Blue</option>
                    <option value="emerald">Emerald</option>
                    <option value="ocean">Ocean Blue</option>
                    <option value="system">System Default</option>
                  </select>
                  <small>Currently active: {theme === "system" ? `System Default (${effectiveTheme})` : ({ dark: "Dark", light: "Light", midnight: "Midnight Blue", emerald: "Emerald", ocean: "Ocean Blue" } as Record<string, string>)[theme]}</small>
                </label>
                <label className="settings-field accent-color-field">
                  <span>Custom accent color</span>
                  <div className="accent-picker-row">
                    <input type="color" aria-label="Choose custom accent color" value={customAccentDraft} onChange={e => setCustomAccentDraft(e.target.value)} />
                    <code>{customAccentDraft.toUpperCase()}</code>
                    <button className="settings-primary-button" type="button" onClick={saveCustomAccent}>Apply accent</button>
                  </div>
                  <small>Changes highlight colors, active navigation and primary actions.</small>
                </label>
              </div>
              <div className="theme-preview-row" aria-label="Available theme previews">
                <span><i className="theme-preview-dot preview-dark" />Dark</span>
                <span><i className="theme-preview-dot preview-light" />Light</span>
                <span><i className="theme-preview-dot preview-midnight" />Midnight</span>
                <span><i className="theme-preview-dot preview-emerald" />Emerald</span>
                <span><i className="theme-preview-dot preview-ocean" />Ocean</span>
              </div>
            </div>

            <div className="settings-section">
              <div className="settings-section-heading">
                <div className="settings-section-icon"><RefreshCw size={19} /></div>
                <div><h4>Dashboard refresh</h4><p>Choose how often the dashboard requests fresh statistics.</p></div>
              </div>
              <div className="settings-control-row">
                <label className="settings-field">
                  <span>Automatic refresh interval</span>
                  <select value={refreshDraft} onChange={e => setRefreshDraft(Number(e.target.value))}>
                    <option value={5}>5 seconds</option>
                    <option value={10}>10 seconds</option>
                    <option value={15}>15 seconds</option>
                    <option value={30}>30 seconds</option>
                    <option value={60}>60 seconds</option>
                  </select>
                  <small>Currently active: {refreshSeconds} seconds</small>
                </label>
                <button className="settings-primary-button" type="button" onClick={saveRefreshInterval}>Save refresh interval</button>
              </div>
            </div>

            <div className="settings-section">
              <div className="settings-section-heading">
                <div className="settings-section-icon"><Server size={19} /></div>
                <div><h4>API endpoint</h4><p>Set the API root URL used by all frontend requests.</p></div>
                <StatusPill value={apiConnectionStatus === "connected" ? "Connected" : apiConnectionStatus === "testing" ? "Testing" : apiConnectionStatus === "failed" ? "Offline" : "Not tested"} />
              </div>
              <label className="settings-field settings-endpoint-field">
                <span>Backend API root URL</span>
                <input
                  type="url"
                  value={apiEndpointDraft}
                  onChange={e => {
                    setApiEndpointDraft(e.target.value);
                    setApiConnectionStatus("unknown");
                    setApiConnectionMessage("");
                  }}
                  placeholder="https://api.example.com"
                  spellCheck={false}
                />
                <small>Current active endpoint: <code>{apiEndpoint}</code></small>
              </label>
              <div className="settings-actions">
                <button className="settings-secondary-button" type="button" onClick={() => void testApiConnection()} disabled={apiConnectionStatus === "testing"}>
                  <Wifi size={16} /> {apiConnectionStatus === "testing" ? "Testing connection..." : "Test connection"}
                </button>
                <button className="settings-primary-button" type="button" onClick={saveApiEndpoint} disabled={apiConnectionStatus !== "connected" || settingsSaving}>
                  <CheckCircle2 size={16} /> Save &amp; apply endpoint
                </button>
              </div>
              {apiConnectionMessage && (
                <p className={`settings-feedback ${apiConnectionStatus === "failed" ? "is-error" : apiConnectionStatus === "connected" ? "is-success" : ""}`}>{apiConnectionMessage}</p>
              )}
              <p className="settings-help">The connection test checks <code>/api/health</code>. The endpoint is applied only after a successful test. A different backend may require you to sign in again.</p>
            </div>

            <div className="settings-section settings-status-section">
              <div className="settings-section-heading">
                <div className="settings-section-icon"><Activity size={19} /></div>
                <div><h4>Service status</h4><p>Latest status reported by the connected backend.</p></div>
              </div>
              <div className="settings-status-grid">
                <div><span>Monitoring</span><strong>{data?.security_status ?? "Checking..."}</strong></div>
                <div><span>API endpoint in use</span><strong className="settings-status-url">{apiEndpoint}</strong></div>
                <div><span>Refresh interval</span><strong>{refreshSeconds} seconds</strong></div>
              </div>
            </div>
            <p className="settings-note">Settings are stored in this browser. API endpoint changes apply to all frontend API requests. The backend must allow this frontend origin through CORS for browser connections to work.</p>
          </section>
        )}
      </main>
    </div>
  );
}

function StatCard({ title, value, icon, color, detail }: { title: string; value: number | undefined; icon: React.ReactNode; color: string; detail: string }) {
  return <div className="stat-card"><div className="stat-top"><span>{title}</span><div className={`stat-icon ${color}`}>{icon}</div></div><div className="stat-value">{value === undefined ? "Ã¢â‚¬â€" : value}</div><div className="stat-detail">{detail}</div></div>;
}
function StatusPill({ value }: { value: string }) {
  return <span className={`status-pill ${value.toLowerCase().replace(/\s+/g, "-")}`}>{value}</span>;
}
function EmptyRow({ colSpan, text }: { colSpan: number; text: string }) {
  return <tr><td colSpan={colSpan} className="empty-row">{text}</td></tr>;
}
function formatDate(value: string | null) {
  if (!value) return "Never";
  const date = new Date(value);
  return Number.isNaN(date.getTime()) ? "Ã¢â‚¬â€" : date.toLocaleString();
}
export default App;
