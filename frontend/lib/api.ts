import type {
  ChatResponse,
  Conversation,
  ConversationListItem,
  DecisionAnalysis,
  Event,
  Insight,
  LongTermMemory,
  ShortTermItem,
} from "./types";

const API_BASE = "http://localhost:8000/api";

async function request<T>(path: string, options?: RequestInit): Promise<T> {
  const res = await fetch(`${API_BASE}${path}`, {
    headers: { "Content-Type": "application/json" },
    ...options,
  });
  if (!res.ok) {
    const err = await res.json().catch(() => ({ detail: "Request failed" }));
    throw new Error(err.detail || `HTTP ${res.status}`);
  }
  if (res.status === 204) return undefined as T;
  return res.json();
}

export const api = {
  // Events
  createEvent: (data: Record<string, unknown>): Promise<Event> =>
    request("/events", { method: "POST", body: JSON.stringify(data) }),

  listEvents: (params?: Record<string, string>): Promise<{ items: Event[]; total: number }> => {
    const qs = params ? "?" + new URLSearchParams(params).toString() : "";
    return request(`/events${qs}`);
  },

  getEvent: (id: string): Promise<Event> => request(`/events/${id}`),

  updateEvent: (id: string, data: Record<string, unknown>): Promise<Event> =>
    request(`/events/${id}`, { method: "PUT", body: JSON.stringify(data) }),

  deleteEvent: (id: string): Promise<void> =>
    request(`/events/${id}`, { method: "DELETE" }),

  reviewDecision: (id: string, data: Record<string, unknown>): Promise<Event> =>
    request(`/events/${id}/review`, { method: "PUT", body: JSON.stringify(data) }),

  // Decision analysis
  analyzeDecisions: (): Promise<DecisionAnalysis> =>
    request("/events/decisions/analyze"),

  // Memories
  createShortTerm: (data: Record<string, unknown>): Promise<ShortTermItem> =>
    request("/memories/short-term", { method: "POST", body: JSON.stringify(data) }),

  listShortTerm: (): Promise<ShortTermItem[]> => request("/memories/short-term"),

  listLongTerm: (params?: Record<string, string>): Promise<LongTermMemory[]> => {
    const qs = params ? "?" + new URLSearchParams(params).toString() : "";
    return request(`/memories/long-term${qs}`);
  },

  // Conversations
  createConversation: (title?: string): Promise<Conversation> =>
    request(`/conversations${title ? `?title=${encodeURIComponent(title)}` : ""}`, {
      method: "POST",
    }),

  listConversations: (): Promise<ConversationListItem[]> =>
    request("/conversations"),

  getConversation: (id: string): Promise<Conversation> =>
    request(`/conversations/${id}`),

  saveMessages: (id: string, messages: Record<string, unknown>[]): Promise<void> =>
    request(`/conversations/${id}/messages`, {
      method: "PUT",
      body: JSON.stringify(messages),
    }),

  deleteConversation: (id: string): Promise<void> =>
    request(`/conversations/${id}`, { method: "DELETE" }),

  // Chat
  chat: (message: string): Promise<ChatResponse> =>
    request("/chat", { method: "POST", body: JSON.stringify({ message }) }),

  // Insights
  generateInsights: (days?: number): Promise<Insight> => {
    const qs = days ? `?days=${days}` : "";
    return request(`/insights/generate${qs}`, { method: "POST", body: JSON.stringify({}) });
  },

  getSummary: (days?: number): Promise<{ summary: string }> => {
    const qs = days ? `?days=${days}` : "";
    return request(`/insights/summary${qs}`);
  },

  listInsights: (): Promise<Insight[]> => request("/insights"),
};
