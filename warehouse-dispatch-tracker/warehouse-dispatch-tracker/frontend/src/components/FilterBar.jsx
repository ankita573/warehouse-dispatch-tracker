import { Search, X } from "lucide-react";

export default function FilterBar({
  search, onSearch, statusFilter, onStatusFilter, delayedOnly, onToggleDelayed, onClear, canClear,
}) {
  return (
    <div className="filters">
      <label className="search-box">
        <Search size={16} />
        <input
          type="text"
          placeholder="Search by shipment number"
          value={search}
          onChange={(e) => onSearch(e.target.value)}
        />
      </label>

      <select
        className="select"
        value={statusFilter}
        onChange={(e) => onStatusFilter(e.target.value)}
        aria-label="Filter by status"
      >
        <option value="all">All statuses</option>
        <option value="pending">Pending (on time)</option>
        <option value="delayed">Delayed</option>
        <option value="dispatched">Dispatched</option>
        <option value="delivered">Delivered</option>
      </select>

      <label className="check">
        <input type="checkbox" checked={delayedOnly} onChange={onToggleDelayed} />
        Show only delayed
      </label>

      <button className="btn btn-ghost" onClick={onClear} disabled={!canClear}>
        <X size={14} /> Clear filters
      </button>
    </div>
  );
}
