"use client";

import { useState } from "react";
import { useRouter } from "next/navigation";
import ResourceForm from "@/components/ResourceForm";
import { api, ResourceCreate } from "@/lib/api";

export default function NewResourcePage() {
  const router = useRouter();
  const [busy, setBusy] = useState(false);

  const handleSubmit = async (values: ResourceCreate) => {
    setBusy(true);
    try {
      const res = await api.createResource(values);
      router.push(`/resources/${res.id}`);
    } finally {
      setBusy(false);
    }
  };

  return (
    <div className="p-6 md:p-8 max-w-3xl space-y-6">
      <header>
        <h2 className="text-2xl font-bold tracking-tight">Capture resource</h2>
        <p className="text-sm text-neutral-500">Add a new learning resource.</p>
      </header>
      <ResourceForm onSubmit={handleSubmit} submitLabel="Create" busy={busy} />
    </div>
  );
}
