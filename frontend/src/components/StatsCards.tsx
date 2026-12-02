"use client";

import { useEffect, useState } from "react";
import { api, Stats } from "@/lib/api";

const statusOrder = ["to_learn", "learning", "learned", "archived"];

export default function StatsCards() {
  const [stats, setStats] = useState<Stats | null>(null);

  useEffect(() => {
    api.getStats().then(setStats).catch(() => setStats(null));
  }, []);

  if (!stats) {
    return <div className="text-sm text-neutral-500">Loading stats…</div>;
  }

  return (
    <div className="grid grid-cols-2 md:grid-cols-4 gap-4">
      <div className="rounded-xl border border-neutral-200 dark:border-neutral-800 bg-white dark:bg-neutral-900 p-4">
        <div className="text-xs text-neutral-500">Total resources</div>
        <div className="text-2xl font-bold mt-1">{stats.total}</div>
      </div>
      <div className="rounded-xl border border-neutral-200 dark:border-neutral-800 bg-white dark:bg-neutral-900 p-4">
        <div className="text-xs text-neutral-500">Added today</div>
        <div className="text-2xl font-bold mt-1">{stats.today_created}</div>
      </div>
      <div className="rounded-xl border border-neutral-200 dark:border-neutral-800 bg-white dark:bg-neutral-900 p-4">
        <div className="text-xs text-neutral-500">Updated today</div>
        <div className="text-2xl font-bold mt-1">{stats.today_updated}</div>
      </div>
      <div className="rounded-xl border border-neutral-200 dark:border-neutral-800 bg-white dark:bg-neutral-900 p-4">
        <div className="text-xs text-neutral-500">Status breakdown</div>
        <div className="mt-2 flex flex-wrap gap-1">
          {statusOrder.map((s) => (
            <span key={s} className="text-xs">
              {s.replace("_", " ")}: {stats.by_status[s] ?? 0}
            </span>
          ))}
        </div>
      </div>
    </div>
  );
}
