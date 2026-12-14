import { AlertTriangle, CheckCircle2, Clock, Truck } from "lucide-react";
import StatusBadge from "./StatusBadge.jsx";

const STATUSES = ["Pending", "Dispatched", "Delivered"];

function formatDate(iso) {
  const [y, m, d] = iso.split("-").map(Number);
  return new Date(y, m - 1, d).toLocaleDateString("en-GB", {
    day: "2-digit", month: "short", year: "numeric",
  });
}

function DelayInfo({ shipment }) {
  const { delay_status: s, delay_message: msg } = shipment;
  if (s === "DELAYED")
    return <span className="delay delay-red"><AlertTriangle size={15} />{msg}</span>;
  if (s === "COMPLETED")
    return <span className="delay delay-green"><CheckCircle2 size={15} />{msg}</span>;
  if (s === "NOT DELAYED")
    return <span className="delay delay-blue"><Truck size={15} />{msg}</span>;
  return <span className="delay delay-grey"><Clock size={15} />{msg}</span>;
}

export default function ShipmentTable({ shipments, updatingId, onStatusChange }) {
  return (
    <div className="table-wrap">
      <table className="table">
        <thead>
          <tr>
            <th>Shipment ID</th>
            <th>Shipment Number</th>
            <th>Target Dispatch Date</th>
            <th>Current Status</th>
            <th>Delay Information</th>
            <th>Action</th>
          </tr>
        </thead>
        <tbody>
          {shipments.map((s) => (
            <tr key={s.id} className={s.is_delayed ? "row-delayed" : ""}>
              <td>#{s.id}</td>
              <td className="strong">{s.shipment_number}</td>
              <td>{formatDate(s.dispatch_date)}</td>
              <td><StatusBadge status={s.status} /></td>
              <td><DelayInfo shipment={s} /></td>
              <td>
                <select
                  className="select select-sm"
                  value={s.status}
                  disabled={updatingId === s.id}
                  onChange={(e) => onStatusChange(s, e.target.value)}
                  aria-label={`Change status of ${s.shipment_number}`}
                >
                  {STATUSES.map((st) => <option key={st} value={st}>{st}</option>)}
                </select>
              </td>
            </tr>
          ))}
        </tbody>
      </table>
    </div>
  );
}
