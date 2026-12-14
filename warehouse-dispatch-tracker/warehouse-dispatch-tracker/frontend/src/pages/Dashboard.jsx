import { useCallback, useEffect, useMemo, useRef, useState } from "react";
import { AlertCircle, Inbox, Loader2 } from "lucide-react";
import Sidebar from "../components/Sidebar.jsx";
import Header from "../components/Header.jsx";
import StatCards from "../components/StatCards.jsx";
import FilterBar from "../components/FilterBar.jsx";
import ShipmentTable from "../components/ShipmentTable.jsx";
import Toast from "../components/Toast.jsx";
import { fetchShipments, getErrorMessage, updateShipmentStatus } from "../services/api.js";

const POLL_MS = 12000; // automatic refresh every 12 seconds

const TITLES = {
  dashboard: "Latest shipments",
  all: "All shipments",
  pending: "Pending shipments (on time)",
  delayed: "Delayed shipments",
  dispatched: "Dispatched shipments",
  delivered: "Delivered shipments",
};

// Shipment's display group: delayed ones are separated from on-time pending ones.
const groupOf = (s) => (s.is_delayed ? "delayed" : s.status.toLowerCase());

export default function Dashboard() {
  const [shipments, setShipments] = useState([]);
  const [loading, setLoading] = useState(true);
  const [refreshing, setRefreshing] = useState(false);
  const [error, setError] = useState("");
  const [lastUpdated, setLastUpdated] = useState(null);
  const [view, setView] = useState("dashboard");
  const [search, setSearch] = useState("");
  const [updatingId, setUpdatingId] = useState(null);
  const [toast, setToast] = useState(null);
  const toastTimer = useRef(null);

  const showToast = useCallback((type, message) => {
    setToast({ type, message });
    clearTimeout(toastTimer.current);
    toastTimer.current = setTimeout(() => setToast(null), 4000);
  }, []);

  const load = useCallback(async (showSpinner = false) => {
    if (showSpinner) setRefreshing(true);
    try {
      const data = await fetchShipments();
      setShipments(data);
      setError("");
      setLastUpdated(new Date());
    } catch (err) {
      setError(getErrorMessage(err));
    } finally {
      setLoading(false);
      if (showSpinner) setRefreshing(false);
    }
  }, []);

  // First load + automatic polling (delay info is recalculated by the server each time)
  useEffect(() => {
    load();
    const id = setInterval(() => load(), POLL_MS);
    return () => clearInterval(id);
  }, [load]);

  useEffect(() => () => clearTimeout(toastTimer.current), []);

  const stats = useMemo(() => {
    const count = (g) => shipments.filter((s) => groupOf(s) === g).length;
    return {
      total: shipments.length,
      pending: count("pending"),
      dispatched: count("dispatched"),
      delivered: count("delivered"),
      delayed: count("delayed"),
    };
  }, [shipments]);

  const statusFilter = view === "dashboard" ? "all" : view;

  const visible = useMemo(() => {
    const q = search.trim().toLowerCase();
    return shipments.filter(
      (s) =>
        (statusFilter === "all" || groupOf(s) === statusFilter) &&
        (!q || s.shipment_number.toLowerCase().includes(q))
    );
  }, [shipments, statusFilter, search]);

  const handleStatusChange = async (shipment, newStatus) => {
    if (newStatus === shipment.status) return;
    setUpdatingId(shipment.id);
    try {
      const res = await updateShipmentStatus(shipment.id, newStatus);
      await load(); // re-fetch: table, delay info and statistics update together
      showToast("success", res.message);
    } catch (err) {
      showToast("error", getErrorMessage(err));
    } finally {
      setUpdatingId(null);
    }
  };

  const handleFilterChange = (value) =>
    setView(value === "all" && view === "dashboard" ? "dashboard" : value);
  const toggleDelayed = () => setView(view === "delayed" ? "all" : "delayed");
  const clearFilters = () => {
    setSearch("");
    setView((v) => (v === "dashboard" ? "dashboard" : "all"));
  };
  const canClear = search !== "" || (view !== "all" && view !== "dashboard");

  return (
    <div className="layout">
      <Sidebar view={view} onSelect={setView} stats={stats} />

      <main className="main">
        <Header onRefresh={() => load(true)} refreshing={refreshing} lastUpdated={lastUpdated} />

        {error && (
          <div className="alert" role="alert">
            <AlertCircle size={18} />
            <span>{error}</span>
            <button className="btn btn-ghost" onClick={() => load(true)}>Try again</button>
          </div>
        )}

        <StatCards stats={stats} />

        <section className="panel">
          <div className="panel-head">
            <h2>{TITLES[view]}</h2>
            <span className="muted">{visible.length} of {shipments.length} shown</span>
          </div>

          <FilterBar
            search={search}
            onSearch={setSearch}
            statusFilter={statusFilter}
            onStatusFilter={handleFilterChange}
            delayedOnly={view === "delayed"}
            onToggleDelayed={toggleDelayed}
            onClear={clearFilters}
            canClear={canClear}
          />

          {loading ? (
            <div className="state"><Loader2 size={28} className="spin" /><p>Loading shipments...</p></div>
          ) : shipments.length === 0 && !error ? (
            <div className="state">
              <Inbox size={28} />
              <p>No shipments yet. New shipments will appear here once they are added to the database.</p>
            </div>
          ) : visible.length === 0 ? (
            <div className="state">
              <Inbox size={28} />
              <p>No shipments match your filters.</p>
              <button className="btn btn-ghost" onClick={clearFilters}>Clear filters</button>
            </div>
          ) : (
            <ShipmentTable shipments={visible} updatingId={updatingId} onStatusChange={handleStatusChange} />
          )}
        </section>
      </main>

      <Toast toast={toast} onClose={() => setToast(null)} />
    </div>
  );
}
