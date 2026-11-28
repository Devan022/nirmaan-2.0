import { cn } from '@/lib/utils';

export function EmptyState({
  title,
  description,
  action,
}: {
  title: string;
  description: string;
  action?: React.ReactNode;
}) {
  return (
    <div className="rounded-lg border border-dashed border-border bg-surface px-6 py-10 text-center">
      <h3 className="font-semibold text-navy-900">{title}</h3>
      <p className="mx-auto mt-1 max-w-md text-sm text-muted-foreground">{description}</p>
      {action ? <div className="mt-4">{action}</div> : null}
    </div>
  );
}

export function Skeleton({ className }: { className?: string }) {
  return (
    <div
      aria-label="Loading"
      className={cn('animate-pulse rounded-sm bg-slate-200', className)}
      role="status"
    />
  );
}

export function InlineAlert({
  children,
  tone = 'info',
}: {
  children: React.ReactNode;
  tone?: 'info' | 'warning' | 'danger';
}) {
  const tones = {
    info: 'border-blue-100 bg-blue-50 text-blue-700',
    warning: 'border-amber-100 bg-amber-50 text-amber-900',
    danger: 'border-red-100 bg-red-50 text-red-800',
  };
  return (
    <div className={cn('rounded-md border px-3 py-2 text-sm', tones[tone])} role="alert">
      {children}
    </div>
  );
}
