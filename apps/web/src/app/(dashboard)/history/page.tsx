import { PhasePage } from "@/components/PhasePage";

export default function SignalHistoryPage() {
  return (
    <PhasePage
      title="Signal history"
      phase="Phases 4 and 6"
      lead="A complete record of every signal, including the candidates that were rejected and the ones that expired un-notified."
      planned={[
        "Search and filters by instrument, strategy version, direction, status and date range.",
        "Outcome per signal — win, loss, neutral, unresolved or void — with the evaluation price and method.",
        "Reason codes for rejected candidates, kept rather than deleted, so the audit trail is complete.",
      ]}
    />
  );
}
