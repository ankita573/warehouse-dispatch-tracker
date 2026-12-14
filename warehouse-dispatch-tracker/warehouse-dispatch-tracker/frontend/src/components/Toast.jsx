import { CheckCircle2, XCircle, X } from "lucide-react";

export default function Toast({ toast, onClose }) {
  if (!toast) return null;
  const Icon = toast.type === "success" ? CheckCircle2 : XCircle;
  return (
    <div className={`toast toast-${toast.type}`} role="status">
      <Icon size={18} />
      <span>{toast.message}</span>
      <button onClick={onClose} aria-label="Close notification"><X size={14} /></button>
    </div>
  );
}
