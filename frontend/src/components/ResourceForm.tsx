"use client";

import { useState } from "react";
import { Resource, ResourceCreate, ResourceType, ResourceStatus } from "@/lib/api";

const types: ResourceType[] = ["youtube", "article", "course", "documentation", "other"];
const statuses: ResourceStatus[] = ["to_learn", "learning", "learned", "archived"];

export type ResourceFormValues = ResourceCreate;

interface Props {
  initial?: Partial<Resource>;
  onSubmit: (values: ResourceFormValues) => Promise<void>;
  submitLabel?: string;
  busy?: boolean;
}

export default function ResourceForm({ initial, onSubmit, submitLabel = "Save", busy }: Props) {
  const [title, setTitle] = useState(initial?.title ?? "");
  const [sourceUrl, setSourceUrl] = useState(initial?.source_url ?? "");
  const [resourceType, setResourceType] = useState<ResourceType>(initial?.resource_type ?? "other");
  const [category, setCategory] = useState(initial?.category ?? "");
  const [tags, setTags] = useState((initial?.tags ?? []).join(", "));
  const [status, setStatus] = useState<ResourceStatus>(initial?.status ?? "to_learn");
  const [understanding, setUnderstanding] = useState(initial?.understanding ?? "");
  const [keyTakeaways, setKeyTakeaways] = useState(initial?.key_takeaways ?? "");
  const [questions, setQuestions] = useState(initial?.questions ?? "");
  const [practical, setPractical] = useState(initial?.practical_applications ?? "");
  const [error, setError] = useState<string | null>(null);

  const handleSubmit = async (e: React.FormEvent) => {
    e.preventDefault();
    setError(null);
    if (!title.trim()) {
      setError("Title is required");
      return;
    }
    const values: ResourceFormValues = {
      title: title.trim(),
      source_url: sourceUrl.trim() || undefined,
      resource_type: resourceType,
      category: category.trim() || undefined,
      tags: tags
        .split(",")
        .map((t) => t.trim())
        .filter(Boolean),
      status,
      understanding: understanding.trim() || undefined,
      key_takeaways: keyTakeaways.trim() || undefined,
      questions: questions.trim() || undefined,
      practical_applications: practical.trim() || undefined,
    };
    try {
      await onSubmit(values);
    } catch (err) {
      setError((err as Error).message);
    }
  };

  const field = "w-full rounded-lg border border-neutral-300 dark:border-neutral-700 bg-transparent px-3 py-2 text-sm";
  const label = "block text-xs font-medium text-neutral-600 dark:text-neutral-400 mb-1";

  return (
    <form onSubmit={handleSubmit} className="space-y-4">
      {error && <div className="text-sm text-rose-600">{error}</div>}
      <div>
        <label className={label}>Title</label>
        <input className={field} value={title} onChange={(e) => setTitle(e.target.value)} required />
      </div>
      <div className="grid grid-cols-1 md:grid-cols-2 gap-4">
        <div>
          <label className={label}>Source URL</label>
          <input className={field} value={sourceUrl} onChange={(e) => setSourceUrl(e.target.value)} placeholder="https://…" />
        </div>
        <div>
          <label className={label}>Resource type</label>
          <select className={field} value={resourceType} onChange={(e) => setResourceType(e.target.value as ResourceType)}>
            {types.map((t) => (
              <option key={t} value={t}>{t}</option>
            ))}
          </select>
        </div>
        <div>
          <label className={label}>Category</label>
          <input className={field} value={category} onChange={(e) => setCategory(e.target.value)} placeholder="e.g. Backend" />
        </div>
        <div>
          <label className={label}>Status</label>
          <select className={field} value={status} onChange={(e) => setStatus(e.target.value as ResourceStatus)}>
            {statuses.map((s) => (
              <option key={s} value={s}>{s.replace("_", " ")}</option>
            ))}
          </select>
        </div>
      </div>
      <div>
        <label className={label}>Tags (comma separated)</label>
        <input className={field} value={tags} onChange={(e) => setTags(e.target.value)} placeholder="python, fastapi" />
      </div>
      <div>
        <label className={label}>Your understanding</label>
        <textarea className={field} rows={5} value={understanding} onChange={(e) => setUnderstanding(e.target.value)} />
      </div>
      <div>
        <label className={label}>Key takeaways</label>
        <textarea className={field} rows={3} value={keyTakeaways} onChange={(e) => setKeyTakeaways(e.target.value)} />
      </div>
      <div>
        <label className={label}>Questions</label>
        <textarea className={field} rows={3} value={questions} onChange={(e) => setQuestions(e.target.value)} />
      </div>
      <div>
        <label className={label}>Practical applications</label>
        <textarea className={field} rows={3} value={practical} onChange={(e) => setPractical(e.target.value)} />
      </div>
      <button
        type="submit"
        disabled={busy}
        className="rounded-lg bg-neutral-900 text-white dark:bg-neutral-100 dark:text-neutral-900 px-4 py-2 text-sm font-medium disabled:opacity-50"
      >
        {busy ? "Saving…" : submitLabel}
      </button>
    </form>
  );
}
