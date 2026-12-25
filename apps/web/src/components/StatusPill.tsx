import type { HealthStatus } from "@/lib/api";

const STYLES: Record<HealthStatus, { label: string; pill: string; dot: string }> = {
  healthy: {
    label: "System healthy",
    pill: "border-ok/35 bg-ok/10 text-ok",
    dot: "bg-ok",
  },
  degraded: {
    label: "Degraded",
    pill: "border-warn/40 bg-warn/10 text-warn",
    dot: "bg-warn",
  },
  disconnected: {
    label: "Disconnected",
    pill: "border-warn/40 bg-warn/10 text-warn",
    dot: "bg-warn",
  },
  paused: {
    label: "Paused",
    pill: "border-hold/40 bg-hold/10 text-hold",
    dot: "bg-hold",
  },
};

export function StatusPill({ status }: { status: HealthStatus | null | undefined }) {
  if (!status) {
    return (
      <span className="inline-flex items-center gap-2 rounded-full border border-rule bg-panel px-3 py-1 text-xs text-ink-soft">
        <span className="size-1.5 rounded-full bg-rule" />
        Checking status
      </span>
    );
  }
  const style = STYLES[status];
  return (
    <span
      role="status"
      className={`inline-flex items-center gap-2 rounded-full border px-3 py-1 text-xs font-medium ${style.pill}`}
    >
      <span className={`size-1.5 rounded-full ${style.dot}`} aria-hidden="true" />
      {style.label}
    </span>
  );
}
