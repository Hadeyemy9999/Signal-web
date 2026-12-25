import { PhasePage } from "@/components/PhasePage";

export default function StrategiesPage() {
  return (
    <PhasePage
      title="Strategies"
      phase="Phases 3 and 6"
      lead="Every strategy lives in the StrategyBox registry. This page will show what is registered and how far its testing has got."
      planned={[
        "Strategy versions with parameters, allowed ranges and testing stage (draft, testing, paper, approved for alerting).",
        "Backtest evidence attached to each version: sample size, win/loss/neutral counts and stated payout assumptions.",
        "The EMA 15/50 crossover strategy is already implemented in the registry at version 1.0.0 and awaits real backtest data.",
      ]}
    />
  );
}
