const API_BASE = process.env.NEXT_PUBLIC_API_URL || "http://localhost:8000";

export type ResourceType = "youtube" | "article" | "course" | "documentation" | "other";
export type ResourceStatus = "to_learn" | "learning" | "learned" | "archived";

export interface Resource {
  id: string;
  title: string;
  source_url: string | null;
  resource_type: ResourceType;
  category: string | null;
  tags: string[];
  status: ResourceStatus;
  understanding: string | null;
  key_takeaways: string | null;
  questions: string | null;
  practical_applications: string | null;
  created_at: string;
  updated_at: string;
  completion_date: string | null;
  obsidian_note_path: string | null;
}

export interface ResourceCreate {
  title: string;
  source_url?: string;
  resource_type?: ResourceType;
  category?: string;
  tags?: string[];
  status?: ResourceStatus;
  understanding?: string;
  key_takeaways?: string;
  questions?: string;
  practical_applications?: string;
}

export interface ResourceUpdate extends Partial<ResourceCreate> {
  completion_date?: string | null;
  obsidian_note_path?: string | null;
}

export interface Stats {
  total: number;
  by_status: Record<string, number>;
  by_type: Record<string, number>;
  today_created: number;
  today_updated: number;
  recent: Resource[];
}

export interface VaultStatus {
  configured: boolean;
  valid: boolean;
  path: string | null;
  error: string | null;
}

export interface ExportResult {
  success: boolean;
  conflict: boolean;
  path: string | null;
  message: string;
}

async function request<T>(path: string, init?: RequestInit): Promise<T> {
  const res = await fetch(`${API_BASE}${path}`, {
    ...init,
    headers: { "Content-Type": "application/json", ...(init?.headers || {}) },
    cache: "no-store",
  });
  if (!res.ok) {
    const text = await res.text();
    throw new Error(text || res.statusText);
  }
  if (res.status === 204) return undefined as T;
  return res.json();
}

export const api = {
  listResources: (params?: {
    search?: string;
    category?: string;
    status?: string;
    type?: string;
  }) => {
    const qs = new URLSearchParams();
    if (params?.search) qs.set("search", params.search);
    if (params?.category) qs.set("category", params.category);
    if (params?.status) qs.set("status", params.status);
    if (params?.type) qs.set("type", params.type);
    const q = qs.toString();
    return request<Resource[]>(`/resources${q ? `?${q}` : ""}`);
  },
  getResource: (id: string) => request<Resource>(`/resources/${id}`),
  createResource: (data: ResourceCreate) =>
    request<Resource>("/resources", { method: "POST", body: JSON.stringify(data) }),
  updateResource: (id: string, data: ResourceUpdate) =>
    request<Resource>(`/resources/${id}`, { method: "PUT", body: JSON.stringify(data) }),
  deleteResource: (id: string) =>
    request<void>(`/resources/${id}`, { method: "DELETE" }),
  exportResource: (id: string, overwrite = false) =>
    request<ExportResult>(`/resources/${id}/export?overwrite=${overwrite}`, { method: "POST" }),
  getStats: () => request<Stats>("/resources/stats"),
  getCategories: () => request<string[]>("/resources/categories"),
  getVaultStatus: () => request<VaultStatus>("/obsidian/status"),
  validateVault: (path?: string) =>
    request<VaultStatus>("/obsidian/validate", {
      method: "POST",
      body: JSON.stringify({ path: path ?? null }),
    }),
};
