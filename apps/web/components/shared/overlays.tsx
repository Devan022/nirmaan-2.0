import { cn } from '@/lib/utils';

export function DialogSurface({
  title,
  description,
  children,
  className,
}: {
  title: string;
  description?: string;
  children: React.ReactNode;
  className?: string;
}) {
  return (
    <section
      aria-describedby={description ? 'dialog-description' : undefined}
      aria-labelledby="dialog-title"
      className={cn(
        'w-full max-w-lg rounded-lg border border-border bg-surface shadow-surface-lg',
        className,
      )}
      role="dialog"
    >
      <header className="border-b border-border px-5 py-4">
        <h2 className="font-semibold text-navy-900" id="dialog-title">
          {title}
        </h2>
        {description ? (
          <p className="mt-1 text-sm text-muted-foreground" id="dialog-description">
            {description}
          </p>
        ) : null}
      </header>
      <div className="p-5">{children}</div>
    </section>
  );
}

export function DrawerSurface({ title, children }: { title: string; children: React.ReactNode }) {
  return (
    <aside
      aria-label={title}
      className="w-full max-w-md border-l border-border bg-surface shadow-surface-lg"
    >
      <header className="border-b border-border px-5 py-4">
        <h2 className="font-semibold text-navy-900">{title}</h2>
      </header>
      <div className="p-5">{children}</div>
    </aside>
  );
}

export function CommandSurface({ children }: { children: React.ReactNode }) {
  return (
    <div
      aria-label="Command menu"
      className="w-full max-w-lg overflow-hidden rounded-lg border border-border bg-surface shadow-surface-lg"
      role="dialog"
    >
      {children}
    </div>
  );
}
