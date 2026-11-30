export function ApiErrorBox({ message }: { message: string }) {
  return (
    <div className="rounded-lg border border-amber-300 bg-amber-50 p-4 text-amber-900 dark:border-amber-700 dark:bg-amber-950 dark:text-amber-100">
      <p className="font-medium">Kon de data niet laden</p>
      <p className="mt-1 text-sm">{message}</p>
    </div>
  );
}

export function EmptyBox({ what }: { what: string }) {
  return (
    <div className="rounded-lg border border-dashed border-slate-300 p-6 text-center text-slate-600 dark:border-slate-700 dark:text-slate-400">
      <p>Nog geen {what} in de database.</p>
      <p className="mt-1 text-sm">
        Laad de seed-data met <code className="font-mono">uv run python -m app.seed</code> (stap 2,
        zie <code className="font-mono">docs/uitleg.md</code>).
      </p>
    </div>
  );
}

export function LoadingRows() {
  return <p className="text-sm text-slate-500">Laden…</p>;
}
