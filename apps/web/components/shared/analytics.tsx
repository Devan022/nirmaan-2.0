import { cn } from '@/lib/utils';

export function MetricCard({
  label,
  value,
  detail,
  trend = 'neutral',
}: {
  label: string;
  value: string;
  detail: string;
  trend?: 'positive' | 'negative' | 'neutral';
}) {
  const trendClass = {
    positive: 'text-success',
    negative: 'text-danger',
    neutral: 'text-muted-foreground',
  };
  return (
    <section className="rounded-lg border border-border bg-surface p-5 shadow-surface-sm">
      <p className="text-sm text-muted-foreground">{label}</p>
      <p className="mt-2 text-2xl font-semibold tracking-tight text-navy-900">{value}</p>
      <p className={cn('mt-2 text-xs font-medium', trendClass[trend])}>{detail}</p>
    </section>
  );
}

export function BarChart({
  data,
  label,
}: {
  data: Array<{ label: string; value: number }>;
  label: string;
}) {
  const maximum = Math.max(...data.map((item) => item.value), 1);
  return (
    <figure aria-label={label} className="space-y-3">
      {data.map((item) => (
        <div className="grid grid-cols-[5rem_1fr_2rem] items-center gap-3 text-xs" key={item.label}>
          <span className="truncate text-muted-foreground">{item.label}</span>
          <div className="h-2 overflow-hidden rounded-full bg-muted">
            <div
              className="h-full rounded-full bg-blue-600"
              style={{ width: `${(item.value / maximum) * 100}%` }}
            />
          </div>
          <span className="text-right font-medium text-navy-900">{item.value}</span>
        </div>
      ))}
    </figure>
  );
}
