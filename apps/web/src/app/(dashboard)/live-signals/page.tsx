import { PhasePage } from "@/components/PhasePage";

export default function LiveSignalsPage() {
  return (
    <PhasePage
      title="Live signals"
      phase="Phase 4"
      lead="Signals appear here the moment the validator accepts them, with enough context to check the call against your own chart."
      planned={[
        "Direction (CALL/UP or PUT/DOWN), instrument, reference price and the exact generation time in UTC.",
        "Validation status and, for anything not shown as a signal, the reason code that stopped it.",
        "Expiry time and countdown, plus per-channel notification status from Phase 5.",
      ]}
    />
  );
}
