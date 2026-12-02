"use client";

import { useEffect, useState } from "react";
import { useParams, useRouter } from "next/navigation";
import ResourceForm from "@/components/ResourceForm";
import StatusBadge from "@/components/StatusBadge";
import { api, Resource, ResourceUpdate } from "@/lib/api";

export default function ResourceDetailPage() {
  const params = useParams();
  const id = params?.id as string;
  const router = useRouter();
  const [resource, setResource] = useState<Resource | null>(null);
  const [editing, setEditing] = useState(false);
  const [busy, setBusy] = useState(false);
  const [exportMsg, setExportMsg] = useState<string | null>(null);
  const [error, setError] = useState<string | null>(null);

  const load = async () => {
    try {
      setResource(await api.getResource(id));
    } catch (e) {
      setError((e as Error).message);
    }
  };

  useEffect(() => {
    if (id) load();
    // eslint-disable-next-line react-hooks/exhaustive-deps
  }, [id]);

  const handleUpdate = async (values: ResourceUpdate) => {
    setBusy(true);
    try {
      const updated = await api.updateResource(id, values);
      setResource(updated);
      setEditing(false);
    } finally {
      setBusy(false);
    }
  };

  const handleExport = async (overwrite = false) => {
    setExportMsg(null);
    try {
      const res = await api.exportResource(id, overwrite);
      if (res.success) {
        setExportMsg(`Exported: ${res.path}`);
        await load();
      } else if (res.conflict) {
        const ok = window.confirm("Note exists. Overwrite?");
        if (ok) await handleExport(true);
        else setExportMsg(res.message);
      } else {
        setExportMsg(res.message);
      }
    } catch (e) {
      setExportMsg((e as Error).message);
    }
  };

  const handleDelete = async () => {
    if (!window.confirm("Delete this resource?")) return;
    await api.deleteResource(id);
    router.push("/resources");
  };

  if (error) return <div className="p-6 text-rose-600">{error}</div>;
  if (!resource) return <div className="p-6 text-neutral-500">Loading…</div>;

  return (
    <div className="p-6 md:p-8 max-w-3xl space-y-6">
      <header className="flex items-start justify-between gap-4">
        <div>
          <h2 className="text-2xl font-bold tracking-tight">{resource.title}</h2>
          <div className="mt-2 flex items-center gap-2">
            <StatusBadge status={resource.status} />
            {resource.category && <span className="text-xs text-neutral-500">{resource.category}</span>}
          </div>
        </div>
        <div className="flex gap-2">
          <button
            onClick={() => handleExport(false)}
            className="rounded-lg bg-emerald-600 text-white px-3 py-2 text-sm font-medium"
          >
            Export to Obsidian
          </button>
          <button
            onClick={() => setEditing((v) => !v)}
            className="rounded-lg border border-neutral-300 dark:border-neutral-700 px-3 py-2 text-sm font-medium"
          >
            {editing ? "Cancel" : "Edit"}
          </button>
          <button
            onClick={handleDelete}
            className="rounded-lg border border-rose-300 text-rose-600 px-3 py-2 text-sm font-medium"
          >
            Delete
          </button>
        </div>
      </header>

      {exportMsg && <div className="text-sm text-neutral-600 dark:text-neutral-400">{exportMsg}</div>}

      {resource.obsidian_note_path && (
        <div className="text-xs text-neutral-500">Obsidian note: {resource.obsidian_note_path}</div>
      )}
      {resource.source_url && (
        <a href={resource.source_url} target="_blank" rel="noreferrer" className="text-sm text-blue-600 dark:text-blue-400 break-all">
          {resource.source_url}
        </a>
      )}

      {editing ? (
        <ResourceForm
          initial={resource}
          onSubmit={handleUpdate}
          submitLabel="Update"
          busy={busy}
        />
      ) : (
        <div className="space-y-4">
          <Section title="Understanding" body={resource.understanding} />
          <Section title="Key takeaways" body={resource.key_takeaways} />
          <Section title="Questions" body={resource.questions} />
          <Section title="Practical applications" body={resource.practical_applications} />
          {resource.tags?.length ? (
            <div className="flex flex-wrap gap-1">
              {resource.tags.map((t) => (
                <span key={t} className="text-xs rounded bg-neutral-100 dark:bg-neutral-800 px-2 py-0.5">{t}</span>
              ))}
            </div>
          ) : null}
        </div>
      )}
    </div>
  );
}

function Section({ title, body }: { title: string; body: string | null }) {
  return (
    <div>
      <h3 className="text-sm font-semibold text-neutral-600 dark:text-neutral-400 mb-1">{title}</h3>
      <div className="text-sm whitespace-pre-wrap">{body || "—"}</div>
    </div>
  );
}
