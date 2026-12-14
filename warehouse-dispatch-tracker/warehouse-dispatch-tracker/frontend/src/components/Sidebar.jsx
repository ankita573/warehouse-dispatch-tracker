import {
  AlertTriangle, CheckCircle2, Clock, LayoutDashboard, Package, Truck, Warehouse,
} from "lucide-react";

const ITEMS = [
  { key: "dashboard", label: "Dashboard", icon: LayoutDashboard },
  { key: "all", label: "All Shipments", icon: Package, count: "total" },
  { key: "pending", label: "Pending Shipments", icon: Clock, count: "pending" },
  { key: "delayed", label: "Delayed Shipments", icon: AlertTriangle, count: "delayed" },
  { key: "dispatched", label: "Dispatched Shipments", icon: Truck, count: "dispatched" },
  { key: "delivered", label: "Delivered Shipments", icon: CheckCircle2, count: "delivered" },
];

export default function Sidebar({ view, onSelect, stats }) {
  return (
    <aside className="sidebar">
      <div className="brand">
        <span className="brand-icon"><Warehouse size={20} /></span>
        <span className="brand-name">Dispatch Tracker</span>
      </div>
      <nav className="nav" aria-label="Main navigation">
        {ITEMS.map(({ key, label, icon: Icon, count }) => (
          <button
            key={key}
            className={`nav-item ${view === key ? "active" : ""} ${key === "delayed" ? "nav-delayed" : ""}`}
            onClick={() => onSelect(key)}
          >
            <Icon size={18} />
            <span className="nav-label">{label}</span>
            {count && <span className="nav-count">{stats[count]}</span>}
          </button>
        ))}
      </nav>
    </aside>
  );
}
