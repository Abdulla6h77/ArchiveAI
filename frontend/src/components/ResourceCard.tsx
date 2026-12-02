import Link from "next/link";
import StatusBadge from "./StatusBadge";
import { Resource } from "@/lib/api";

export default function ResourceCard({ resource }: { resource: Resource }) {
  return (
    <Link
      href={`/resources/${resource.id}`}
      className="block rounded-xl border border-neutral-200 dark:border-neutral-800 bg-white dark:bg-neutral-900 p-4 hover:shadow-sm transition"
    >
      <div className="flex items-start justify-between gap-2">
        <h3 className="font-semibold text-sm leading-snug line-clamp-2">{resource.title}</h3>
        <StatusBadge status={resource.status} />
      </div>
      {resource.category && (
        <div className="text-xs text-neutral-500 mt-1">{resource.category}</div>
      )}
      {resource.source_url && (
        <div className="text-xs text-blue-600 dark:text-blue-400 mt-2 truncate">{resource.source_url}</div>
      )}
      {resource.understanding && (
        <p className="text-xs text-neutral-600 dark:text-neutral-400 mt-2 line-clamp-3">{resource.understanding}</p>
      )}
      {resource.tags?.length ? (
        <div className="mt-2 flex flex-wrap gap-1">
          {resource.tags.map((t) => (
            <span key={t} className="text-[10px] rounded bg-neutral-100 dark:bg-neutral-800 px-1.5 py-0.5">
              {t}
            </span>
          ))}
        </div>
      ) : null}
    </Link>
  );
}
