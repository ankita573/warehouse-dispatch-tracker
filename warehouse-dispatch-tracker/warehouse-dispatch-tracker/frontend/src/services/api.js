import axios from "axios";

// Empty baseURL = same origin; Vite proxies /api to FastAPI (see vite.config.js).
// To call the backend directly, create frontend/.env with VITE_API_URL=http://127.0.0.1:8000
const client = axios.create({
  baseURL: import.meta.env.VITE_API_URL || "",
  timeout: 10000,
});

export async function fetchShipments() {
  const res = await client.get("/api/shipments");
  return res.data;
}

export async function updateShipmentStatus(id, status) {
  const res = await client.post("/api/status-update", { id, status });
  return res.data;
}

export function getErrorMessage(err) {
  if (err.response) {
    const detail = err.response.data?.detail;
    if (typeof detail === "string") return detail;
    if (Array.isArray(detail)) return detail.map((d) => d.msg).join(", ");
    return `Server error (${err.response.status}).`;
  }
  if (err.code === "ECONNABORTED") return "The server took too long to respond.";
  return "Cannot reach the backend. Make sure it is running on http://127.0.0.1:8000.";
}
