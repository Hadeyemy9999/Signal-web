import { PhasePage } from "@/components/PhasePage";

export default function MarketsPage() {
  return (
    <PhasePage
      title="Markets"
      phase="Phase 2"
      lead="The eight instruments you chose, mapped to Deriv symbols, with an honest view of feed health."
      planned={[
        "EUR/USD, USD/JPY, USD/CAD, GBP/USD, XAU/USD, XAG/USD, BTC/USD and ETH/USD with their Deriv symbol mapping.",
        "Last closed 1-minute candle time, provider connection state and any missing or duplicate candles.",
        "Which of the eight symbols Deriv actually offers for your region — checked when the adapter first connects.",
      ]}
    />
  );
}
