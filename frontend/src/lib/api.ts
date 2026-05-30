const API_BASE = process.env.NEXT_PUBLIC_API_URL || "http://localhost:8000";

async function request<T>(path: string, options?: RequestInit): Promise<T> {
  const res = await fetch(`${API_BASE}/api/v1${path}`, {
    headers: { "Content-Type": "application/json", ...options?.headers },
    ...options,
  });
  if (!res.ok) {
    const text = await res.text();
    throw new Error(`API error ${res.status}: ${text}`);
  }
  if (res.status === 204) return undefined as T;
  return res.json();
}

export const api = {
  teachers: {
    list: () => request<any[]>(`/teachers`),
    create: (data: any) => request<any>(`/teachers`, { method: "POST", body: JSON.stringify(data) }),
    update: (id: number, data: any) => request<any>(`/teachers/${id}`, { method: "PUT", body: JSON.stringify(data) }),
    delete: (id: number) => request<any>(`/teachers/${id}`, { method: "DELETE" }),
  },
  subjects: {
    list: () => request<any[]>(`/subjects`),
    create: (data: any) => request<any>(`/subjects`, { method: "POST", body: JSON.stringify(data) }),
    delete: (id: number) => request<any>(`/subjects/${id}`, { method: "DELETE" }),
  },
  groups: {
    list: () => request<any[]>(`/groups`),
    create: (data: any) => request<any>(`/groups`, { method: "POST", body: JSON.stringify(data) }),
    delete: (id: number) => request<any>(`/groups/${id}`, { method: "DELETE" }),
  },
  rooms: {
    list: () => request<any[]>(`/rooms`),
    create: (data: any) => request<any>(`/rooms`, { method: "POST", body: JSON.stringify(data) }),
    delete: (id: number) => request<any>(`/rooms/${id}`, { method: "DELETE" }),
  },
  timeslots: {
    list: () => request<any[]>(`/timeslots`),
    create: (data: any) => request<any>(`/timeslots`, { method: "POST", body: JSON.stringify(data) }),
  },
  lessons: {
    list: () => request<any[]>(`/lessons`),
    create: (data: any) => request<any>(`/lessons`, { method: "POST", body: JSON.stringify(data) }),
    delete: (id: number) => request<any>(`/lessons/${id}`, { method: "DELETE" }),
  },
  constraints: {
    list: () => request<any[]>(`/constraints`),
    create: (data: any) => request<any>(`/constraints`, { method: "POST", body: JSON.stringify(data) }),
    delete: (id: number) => request<any>(`/constraints/${id}`, { method: "DELETE" }),
    getTypes: () => request<string[]>(`/constraints/types`),
    explain: (data: any) => request<any>(`/constraints/explain`, { method: "POST", body: JSON.stringify(data) }),
  },
  schedules: {
    list: () => request<any[]>(`/schedules`),
    get: (id: number) => request<any>(`/schedules/${id}`),
    generate: (name: string) => request<any>(`/schedules/generate`, { method: "POST", body: JSON.stringify({ name }) }),
    delete: (id: number) => request<any>(`/schedules/${id}`, { method: "DELETE" }),
  },
  ai: {
    parseConstraint: (text: string) => request<any>(`/ai/parse-constraint`, { method: "POST", body: JSON.stringify({ text }) }),
    summarize: (id: number) => request<any>(`/ai/summarize/${id}`, { method: "POST" }),
  },
};
