import UrlForm from "@/components/UrlForm";
import StatsCards from "@/components/StatsCards";
import VaultStatusCard from "@/components/VaultStatus";
import ResourceCard from "@/components/ResourceCard";
import { api } from "@/lib/api";

export default async function Home() {
  let recent: Awaited<ReturnType<typeof api.getStats>>["recent"] = [];
  try {
    const stats = await api.getStats();
    recent = stats.recent;
  } catch {
    recent = [];
  }

  return (
    <div className="p-6 md:p-8 space-y-6">
      <header className="space-y-2">
        <h2 className="text-2xl font-bold tracking-tight">Dashboard</h2>
        <p className="text-sm text-neutral-500">Capture, learn, and archive your knowledge.</p>
      </header>

      <UrlForm />

      <StatsCards />

      <div className="grid grid-cols-1 lg:grid-cols-3 gap-6">
        <div className="lg:col-span-2 space-y-3">
          <h3 className="text-sm font-semibold text-neutral-600 dark:text-neutral-400">Recent activity</h3>
          {recent.length === 0 ? (
            <div className="text-sm text-neutral-500">No resources yet. Capture your first URL above.</div>
          ) : (
            <div className="grid grid-cols-1 md:grid-cols-2 gap-3">
              {recent.map((r) => (
                <ResourceCard key={r.id} resource={r} />
              ))}
            </div>
          )}
        </div>
        <div>
          <VaultStatusCard />
        </div>
      </div>
    </div>
  );
}
