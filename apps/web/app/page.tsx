import { HomePage } from '@/components/marketing/home-page';
import { PublicShell } from '@/components/marketing/public-shell';

export default function Page() {
  return (
    <PublicShell>
      <HomePage />
    </PublicShell>
  );
}
