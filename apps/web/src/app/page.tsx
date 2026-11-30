import Link from "next/link";

const STEPS = [
  { title: "Basis opzetten", done: true },
  { title: "Spots, IKO-scholen en organisaties inladen", done: false },
  { title: "Windcondities en spot-rating per seizoen", done: false },
  { title: "Zoeken op maand, budget, niveau en land", done: false },
  { title: "Reizen automatisch binnenhalen (scrapers)", done: false },
  { title: "Reviews over spots", done: false },
  { title: "Chat-zoekfunctie (RAG)", done: false },
  { title: "Live zetten", done: false },
];

export default function Home() {
  return (
    <div className="space-y-10">
      <section className="space-y-4">
        <h1 className="text-4xl font-bold tracking-tight">Waar ga jij kiten?</h1>
        <p className="max-w-2xl text-lg text-slate-600 dark:text-slate-300">
          Kitereizen van organisaties uit verschillende landen op één plek. Zoek op maand, budget en
          niveau, bekijk de windcondities per seizoen en lees wat andere kiters van een spot vinden.
        </p>
        <div className="flex gap-3">
          <Link
            href="/spots"
            className="rounded-full bg-sky-600 px-5 py-2 text-sm font-medium text-white hover:bg-sky-700"
          >
            Bekijk spots
          </Link>
          <Link
            href="/operators"
            className="rounded-full border border-slate-300 px-5 py-2 text-sm font-medium hover:bg-slate-100 dark:border-slate-700 dark:hover:bg-slate-900"
          >
            Reisorganisaties
          </Link>
        </div>
      </section>

      <section>
        <h2 className="mb-3 text-xl font-semibold">Roadmap</h2>
        <ol className="space-y-2">
          {STEPS.map((step, i) => (
            <li key={step.title} className="flex items-center gap-3">
              <span
                className={`flex h-6 w-6 items-center justify-center rounded-full text-xs ${
                  step.done
                    ? "bg-emerald-600 text-white"
                    : "border border-slate-300 text-slate-500 dark:border-slate-700"
                }`}
              >
                {step.done ? "✓" : i + 1}
              </span>
              <span className={step.done ? "" : "text-slate-600 dark:text-slate-400"}>
                {step.title}
              </span>
            </li>
          ))}
        </ol>
      </section>
    </div>
  );
}
