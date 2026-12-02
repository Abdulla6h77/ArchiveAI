"use client";

import { useEffect, useState } from "react";
import { api, VaultStatus as VaultStatusType } from "@/lib/api";

export default function VaultStatusCard() {
  const [status, setStatus] = useState<VaultStatusType | null>(null);
  const [pathInput, setPathInput] = useState("");
  const [message, setMessage] = useState<string | null>(null);

  const refresh = async () => {
    try {
      setStatus(await api.getVaultStatus());
    } catch (e) {
      setMessage((e as Error).message);
    }
  };

  useEffect(() => {
    refresh();
  }, []);

  const validate = async () => {
    try {
      const res = await api.validateVault(pathInput || undefined);
      setStatus(res);
      setMessage(res.valid ? "Vault path is valid." : res.error || "Invalid path");
    } catch (e) {
      setMessage((e as Error).message);
    }
  };

  return (
    <div className="rounded-xl border border-neutral-200 dark:border-neutral-800 bg-white dark:bg-neutral-900 p-4">
      <div className="flex items-center justify-between">
        <h3 className="text-sm font-semibold">Obsidian vault</h3>
        <span
          className={`text-xs font-medium px-2 py-0.5 rounded-full ${
            status?.valid
              ? "bg-emerald-100 text-emerald-800 dark:bg-emerald-900/40 dark:text-emerald-200"
              : "bg-rose-100 text-rose-800 dark:bg-rose-900/40 dark:text-rose-200"
          }`}
        >
          {status?.valid ? "Connected" : "Not connected"}
        </span>
      </div>
      <p className="text-xs text-neutral-500 mt-2 break-all">
        {status?.path || "No vault path configured. Set OBSIDIAN_VAULT_PATH in backend/.env"}
      </p>
      {status?.error && <p className="text-xs text-rose-600 mt-1">{status.error}</p>}
      <div className="mt-3 flex gap-2">
        <input
          value={pathInput}
          onChange={(e) => setPathInput(e.target.value)}
          placeholder="Validate a vault path…"
          className="flex-1 text-xs rounded-md border border-neutral-300 dark:border-neutral-700 bg-transparent px-2 py-1"
        />
        <button
          onClick={validate}
          className="text-xs rounded-md bg-neutral-900 text-white dark:bg-neutral-100 dark:text-neutral-900 px-3 py-1"
        >
          Validate
        </button>
      </div>
      {message && <p className="text-xs text-neutral-500 mt-2">{message}</p>}
    </div>
  );
}
