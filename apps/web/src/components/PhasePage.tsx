import Link from "next/link";

interface PhasePageProps {
  title: string;
  phase: string;
  lead: string;
  planned: string[];
}

/** Honest placeholder for dashboard sections that ship in a later phase. */
export function PhasePage({ title, phase, lead, planned }: PhasePageProps) {
  return (
    <section className="mx-auto max-w-3xl">
      <header className="border-b border-rule pb-5">
        <h1 className="font-display text-3xl tracking-tight text-ink md:text-4xl">{title}</h1>
        <p className="mt-2 max-w-[60ch] text-[15px] leading-relaxed text-ink-soft">{lead}</p>
      </header>

      <div className="mt-6 rounded-md border border-rule bg-panel px-6 py-5">
        <p className="text-sm font-medium text-ink">Not built yet — planned for {phase}.</p>
        <p className="mt-1 text-sm text-ink-soft">
          This page is a placeholder. Nothing on it is simulated or live.
        </p>
        <h2 className="mt-5 font-display text-lg text-ink">What will live here</h2>
        <ul className="mt-2 space-y-2">
          {planned.map((item) => (
            <li key={item} className="flex gap-3 text-[15px] leading-relaxed text-ink">
              <span aria-hidden="true" className="mt-2.5 h-px w-4 shrink-0 bg-cobalt" />
              <span>{item}</span>
            </li>
          ))}
        </ul>
      </div>

      <p className="mt-5 text-sm text-ink-soft">
        <Link href="/overview" className="text-cobalt underline decoration-cobalt/40 underline-offset-4 hover:decoration-cobalt">
          Back to overview
        </Link>
      </p>
    </section>
  );
}
