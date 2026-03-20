// LeveledLife Chronicle — Main App Component
// Version: v0.2.0
//
// This is the root React component. It sets up routing and the app shell.
// Phase 4 will expand this with full navigation and dashboard.

import React, { useEffect, useState } from "react";
import "./App.css";

/** Shape of the health check API response */
interface HealthStatus {
  status: string;
  service: string;
  version: string;
  database: string;
}

/**
 * App — Root component for LeveledLife Chronicle.
 *
 * Currently displays a minimal status screen with API health check.
 * Will be expanded in Phase 4 with full navigation:
 * Status | Skills | Journal | Avatar/Office | Achievements | Chronicle
 */
const App: React.FC = () => {
  // Track the API health status
  const [health, setHealth] = useState<HealthStatus | null>(null);
  const [error, setError] = useState<string | null>(null);

  // Fetch health status from the backend on mount
  useEffect(() => {
    const apiUrl = process.env.REACT_APP_API_URL || "http://localhost:8000";
    fetch(`${apiUrl}/health`)
      .then((res) => res.json())
      .then((data: HealthStatus) => setHealth(data))
      .catch((err) => setError(`API unreachable: ${err.message}`));
  }, []);

  return (
    <div className="app">
      {/* Header bar */}
      <header className="app-header">
        <h1 className="app-title glow-text">LeveledLife Chronicle</h1>
        <p className="app-subtitle">The system has recognized your growth.</p>
      </header>

      {/* Main content area */}
      <main className="app-main">
        <div className="status-card glow-box">
          <h2>System Status</h2>

          {/* Show health check results */}
          {error && <p className="status-error">{error}</p>}
          {health && (
            <div className="status-details">
              <div className="status-row">
                <span className="status-label">Service</span>
                <span className="status-value">{health.service}</span>
              </div>
              <div className="status-row">
                <span className="status-label">Version</span>
                <span className="status-value">{health.version}</span>
              </div>
              <div className="status-row">
                <span className="status-label">Status</span>
                <span
                  className={`status-value ${
                    health.status === "healthy" ? "text-success" : "text-warning"
                  }`}
                >
                  {health.status.toUpperCase()}
                </span>
              </div>
              <div className="status-row">
                <span className="status-label">Database</span>
                <span
                  className={`status-value ${
                    health.database === "connected"
                      ? "text-success"
                      : "text-warning"
                  }`}
                >
                  {health.database.toUpperCase()}
                </span>
              </div>
            </div>
          )}

          {/* Loading state */}
          {!health && !error && <p className="status-loading">Connecting to system...</p>}
        </div>
      </main>
    </div>
  );
};

export default App;
