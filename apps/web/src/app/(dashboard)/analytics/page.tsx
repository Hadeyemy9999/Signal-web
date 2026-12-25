import { PhasePage } from "@/components/PhasePage";

export default function AnalyticsPage() {
  return (
    <PhasePage
      title="Analytics"
      phase="Phase 6"
      lead="Paper-trading statistics for each strategy version, reported with their assumptions in view."
      planned={[
        "Win, loss and neutral counts by market, timeframe, strategy and session.",
        "Payout-adjusted expectancy using a payout ratio you set yourself — win rate alone never establishes an edge.",
        "Longest losing streak as a drawdown-style risk measure, with the sample size beside every figure.",
      ]}
    />
  );
}
