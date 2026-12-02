import { ResourceStatus } from "@/lib/api";

const labels: Record<ResourceStatus, string> = {
  to_learn: "To Learn",
  learning: "Learning",
  learned: "Learned",
  archived: "Archived",
};

const colors: Record<ResourceStatus, string> = {
  to_learn: "bg-neutral-200 text-neutral-800 dark:bg-neutral-800 dark:text-neutral-200",
  learning: "bg-amber-100 text-amber-800 dark:bg-amber-900/40 dark:text-amber-200",
  learned: "bg-emerald-100 text-emerald-800 dark:bg-emerald-900/40 dark:text-emerald-200",
  archived: "bg-neutral-300 text-neutral-700 dark:bg-neutral-700 dark:text-neutral-300",
};

export default function StatusBadge({ status }: { status: ResourceStatus }) {
  return (
    <span className={`inline-flex items-center rounded-full px-2 py-0.5 text-xs font-medium ${colors[status]}`}>
      {labels[status]}
    </span>
  );
}
