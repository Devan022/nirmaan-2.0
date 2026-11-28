import { PublicFooter } from './public-footer';
import { PublicHeader } from './public-header';

export function PublicShell({ children }: { children: React.ReactNode }) {
  return (
    <>
      <PublicHeader />
      <main>{children}</main>
      <PublicFooter />
    </>
  );
}
