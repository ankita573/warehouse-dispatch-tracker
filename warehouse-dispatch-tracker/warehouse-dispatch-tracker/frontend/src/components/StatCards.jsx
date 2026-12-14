import { AlertTriangle, CheckCircle2, Clock, Package, Truck } from "lucide-react";

const CARDS = [
  { key: "total", label: "Total Shipments", icon: Package, tone: "slate" },
  { key: "pending", label: "Pending Shipments", icon: Clock, tone: "grey", hint: "On time" },
  { key: "dispatched", label: "Dispatched Shipments", icon: Truck, tone: "blue" },
  { key: "delivered", label: "Delivered Shipments", icon: CheckCircle2, tone: "green" },
  { key: "delayed", label: "Delayed Shipments", icon: AlertTriangle, tone: "red", hint: "Pending past date" },
];

export default function StatCards({ stats }) {
  return (
    <section className="stats" aria-label="Shipment statistics">
      {CARDS.map(({ key, label, icon: Icon, tone, hint }) => (
        <div key={key} className={`stat-card tone-${tone}`}>
          <div className="stat-icon"><Icon size={20} /></div>
          <div>
            <div className="stat-value">{stats[key]}</div>
            <div className="stat-label">{label}</div>
            {hint && <div className="stat-hint">{hint}</div>}
          </div>
        </div>
      ))}
    </section>
  );
}
