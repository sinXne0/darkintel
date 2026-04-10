import { NavLink, Route, Routes } from "react-router-dom";

import { ActorsPage } from "./pages/ActorsPage";
import { AlertsPage } from "./pages/AlertsPage";
import { DashboardPage } from "./pages/DashboardPage";
import { FindingsPage } from "./pages/FindingsPage";
import { IngestionPage } from "./pages/IngestionPage";
import { InvestigationsPage } from "./pages/InvestigationsPage";
import { MonitoringProfilesPage } from "./pages/MonitoringProfilesPage";
import { SourcesPage } from "./pages/SourcesPage";
import { SuppressionRulesPage } from "./pages/SuppressionRulesPage";
import { WatchlistPage } from "./pages/WatchlistPage";


export function App() {
  return (
    <div className="app-shell">
      <aside className="sidebar">
        <div className="brand-block">
          <p className="eyebrow">Arasaka Systems</p>
          <h1>DarkIntel Command</h1>
          <p className="lede">
            Black-site exposure monitoring for RSS, scrape, and file-fed intelligence.
          </p>
        </div>

        <div className="brand-seal">
          <span className="seal-mark">A</span>
          <div>
            <p className="meta-label">Division</p>
            <strong>Threat Intelligence</strong>
          </div>
        </div>

        <nav className="nav">
          <NavLink to="/">Dashboard</NavLink>
          <NavLink to="/investigations">Investigations</NavLink>
          <NavLink to="/actors">Actors</NavLink>
          <NavLink to="/findings">Findings</NavLink>
          <NavLink to="/alerts">Alerts</NavLink>
          <NavLink to="/watchlist">Watchlist</NavLink>
          <NavLink to="/monitoring-profiles">Profiles</NavLink>
          <NavLink to="/suppression-rules">Suppression</NavLink>
          <NavLink to="/sources">Sources</NavLink>
          <NavLink to="/ingestion">Ingestion</NavLink>
        </nav>
      </aside>

      <main className="content">
        <div className="topbar">
          <div>
            <p className="meta-label">Operating mode</p>
            <strong>Defensive collection only</strong>
          </div>
          <div className="topbar-status">
            <span className="status-chip live">Live</span>
            <span className="status-chip">Free-source pipeline</span>
          </div>
        </div>
        <Routes>
          <Route path="/" element={<DashboardPage />} />
          <Route path="/investigations" element={<InvestigationsPage />} />
          <Route path="/actors" element={<ActorsPage />} />
          <Route path="/findings" element={<FindingsPage />} />
          <Route path="/alerts" element={<AlertsPage />} />
          <Route path="/watchlist" element={<WatchlistPage />} />
          <Route path="/monitoring-profiles" element={<MonitoringProfilesPage />} />
          <Route path="/suppression-rules" element={<SuppressionRulesPage />} />
          <Route path="/sources" element={<SourcesPage />} />
          <Route path="/ingestion" element={<IngestionPage />} />
        </Routes>
      </main>
    </div>
  );
}
