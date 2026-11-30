import { Suspense } from "react";
import { connection } from "next/server";
import { ApiErrorBox, EmptyBox, LoadingRows } from "@/components/ApiState";
import { ApiError, apiGet, type Operator } from "@/lib/api";
import { countryName, flag } from "@/lib/format";

export const metadata = { title: "Organisaties · wanttokite" };

export default function OperatorsPage() {
  return (
    <div className="space-y-6">
      <div>
        <h1 className="text-3xl font-bold tracking-tight">Reisorganisaties</h1>
        <p className="mt-1 text-slate-600 dark:text-slate-400">
          Organisaties die kitereizen aanbieden, met hun land van herkomst.
        </p>
      </div>
      <Suspense fallback={<LoadingRows />}>
        <OperatorList />
      </Suspense>
    </div>
  );
}

async function OperatorList() {
  await connection();
  let operators: Operator[];
  try {
    operators = await apiGet<Operator[]>("/operators");
  } catch (e) {
    if (e instanceof ApiError) return <ApiErrorBox message={e.message} />;
    throw e;
  }
  if (operators.length === 0) return <EmptyBox what="reisorganisaties" />;

  return (
    <ul className="grid gap-4 sm:grid-cols-2">
      {operators.map((op) => (
        <li
          key={op.slug}
          className="rounded-lg border border-slate-200 p-4 dark:border-slate-800"
        >
          <div className="flex items-baseline justify-between gap-2">
            <h2 className="font-semibold">{op.name}</h2>
            <span className="shrink-0 text-sm" title={countryName(op.country_of_origin)}>
              {flag(op.country_of_origin)} {countryName(op.country_of_origin)}
            </span>
          </div>
          {op.price_from && (
            <p className="mt-1 text-sm text-slate-600 dark:text-slate-400">
              vanaf {op.currency} {Number(op.price_from).toLocaleString("nl-NL")}
            </p>
          )}
          {op.website && (
            <a
              href={op.website}
              className="mt-2 inline-block text-sm text-sky-600 hover:underline"
              target="_blank"
              rel="noreferrer"
            >
              Website ↗
            </a>
          )}
        </li>
      ))}
    </ul>
  );
}
