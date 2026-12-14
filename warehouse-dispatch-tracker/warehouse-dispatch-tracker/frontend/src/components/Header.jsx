import { RefreshCw } from "lucide-react";

export default function Header({ onRefresh, refreshing, lastUpdated }) {
  const today = new Date().toLocaleDateString("en-GB", {
    weekday: "long", day: "numeric", month: "long", year: "numeric",
  });
  return (
    <header className="header">
      <div>
        <h1>Warehouse Dispatch Tracker</h1>
        <p className="subtitle">
          Monitor outgoing shipments and see which ones are past their dispatch date.
        </p>
      </div>
      <div className="header-actions">
        <div className="date-box">
          <span className="date-today">{today}</span>
          {lastUpdated && (
            <span className="date-updated">
              Updated {lastUpdated.toLocaleTimeString("en-GB")}
            </span>
          )}
        </div>
        <button className="btn btn-primary" onClick={onRefresh} disabled={refreshing}>
          <RefreshCw size={16} className={refreshing ? "spin" : ""} />
          Refresh
        </button>
      </div>
    </header>
  );
}
