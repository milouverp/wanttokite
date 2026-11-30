import { Suspense } from "react";
import { connection } from "next/server";
import { ApiErrorBox, EmptyBox, LoadingRows } from "@/components/ApiState";
import { ApiError, apiGet, type Spot } from "@/lib/api";
import { flag, levelName, monthName } from "@/lib/format";

export const metadata = { title: "Spots · wanttokite" };

export default function SpotsPage() {
  return (
    <div className="space-y-6">
      <div>
        <h1 className="text-3xl font-bold tracking-tight">Kitespots</h1>
        <p className="mt-1 text-slate-600 dark:text-slate-400">
          Spots met IKO-gecertificeerde scholen. De beste maanden zijn voorlopig aannames; in stap 3
          komen echte windstatistieken.
        </p>
      </div>
      <Suspense fallback={<LoadingRows />}>
        <SpotTable />
      </Suspense>
    </div>
  );
}

async function SpotTable() {
  await connection();
  let spots: Spot[];
  try {
    spots = await apiGet<Spot[]>("/spots");
  } catch (e) {
    if (e instanceof ApiError) return <ApiErrorBox message={e.message} />;
    throw e;
  }
  if (spots.length === 0) return <EmptyBox what="spots" />;

  return (
    <div className="overflow-x-auto">
      <table className="w-full text-left text-sm">
        <thead className="border-b border-slate-200 text-slate-500 dark:border-slate-800">
          <tr>
            <th className="py-2 pr-4 font-medium">Spot</th>
            <th className="py-2 pr-4 font-medium">Land</th>
            <th className="py-2 pr-4 font-medium">Beste maanden</th>
            <th className="py-2 pr-4 font-medium">Niveau</th>
            <th className="py-2 font-medium">IKO</th>
          </tr>
        </thead>
        <tbody>
          {spots.map((spot) => (
            <tr key={spot.slug} className="border-b border-slate-100 dark:border-slate-900">
              <td className="py-2 pr-4 font-medium">{spot.name}</td>
              <td className="py-2 pr-4">
                {flag(spot.country_code)} {spot.country}
              </td>
              <td className="py-2 pr-4">{spot.best_months.map(monthName).join(", ")}</td>
              <td className="py-2 pr-4">{spot.levels.map(levelName).join(", ")}</td>
              <td className="py-2">{spot.has_iko_school ? "✓" : ""}</td>
            </tr>
          ))}
        </tbody>
      </table>
    </div>
  );
}
