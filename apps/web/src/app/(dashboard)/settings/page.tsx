import { PhasePage } from "@/components/PhasePage";

export default function SettingsPage() {
  return (
    <PhasePage
      title="Settings"
      phase="Phases 5 and 6"
      lead="Connection, notification and safety controls for the single owner account."
      planned={[
        "Deriv connection check and the eight-instrument mapping from Phase 2.",
        "Telegram destination test message, quiet hours and your display timezone from Phase 5.",
        "The global pause and kill switch, each audited, before any live notification is enabled.",
      ]}
    />
  );
}
