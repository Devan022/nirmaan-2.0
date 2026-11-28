export default function Loading() {
  return (
    <main aria-label="Loading page" className="mx-auto max-w-7xl px-5 py-16 lg:px-8">
      <div className="h-4 w-32 animate-pulse rounded bg-slate-200" />
      <div className="mt-5 h-12 max-w-xl animate-pulse rounded bg-slate-200" />
      <div className="mt-3 h-12 max-w-2xl animate-pulse rounded bg-slate-200" />
    </main>
  );
}
