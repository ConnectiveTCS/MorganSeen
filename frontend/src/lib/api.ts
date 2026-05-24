export type AuthResponse = {
  token: string;
  user: { id: number; email: string; username: string };
};

export type PartnerProfile = {
  id: number;
  name: string;
  relationship_context: string;
  attention_preferences: string;
};

export type FollowUp = {
  id: number;
  partner: number;
  context: string;
  due_at: string;
  completed_at: string | null;
  snoozed_until: string | null;
  last_notified_at: string | null;
};

export type TodayAction = {
  kind:
    | "create_partner"
    | "overdue_follow_up"
    | "due_follow_up"
    | "daily_check_in"
    | "presence_mode"
    | "repair_reflection"
    | "weekly_review"
    | "steady_presence";
  verb: "notice" | "ask" | "listen" | "remember" | "repair";
  title: string;
  prompt: string;
  partner?: PartnerProfile;
  follow_up?: FollowUp;
  week_start?: string;
};

export type NotificationPreference = {
  id: number;
  push_enabled: boolean;
  reminder_time: string;
};

const TOKEN_KEY = "seen.auth.token";

export function getToken() {
  return localStorage.getItem(TOKEN_KEY);
}

export function setToken(token: string) {
  localStorage.setItem(TOKEN_KEY, token);
}

export function clearToken() {
  localStorage.removeItem(TOKEN_KEY);
}

async function request<T>(path: string, options: RequestInit = {}): Promise<T> {
  const token = getToken();
  const response = await fetch(path, {
    ...options,
    headers: {
      "Content-Type": "application/json",
      ...(token ? { Authorization: `Token ${token}` } : {}),
      ...options.headers
    }
  });
  if (!response.ok) {
    const body = await response.text();
    let message = `Request failed with ${response.status}`;
    try {
      const data = JSON.parse(body) as Record<string, unknown>;
      message = Object.entries(data)
        .map(([key, value]) => `${key}: ${Array.isArray(value) ? value.join(", ") : String(value)}`)
        .join("\n");
    } catch {
      const plainText = body.replace(/<[^>]*>/g, " ").replace(/\s+/g, " ").trim();
      message = plainText || message;
    }
    throw new Error(message);
  }
  if (response.status === 204) {
    return undefined as T;
  }
  return response.json() as Promise<T>;
}

export const api = {
  register(payload: { email: string; password: string }) {
    return request<AuthResponse>("/api/auth/register/", {
      method: "POST",
      body: JSON.stringify({ ...payload, username: payload.email })
    });
  },
  login(payload: { email: string; password: string }) {
    return request<AuthResponse>("/api/auth/login/", {
      method: "POST",
      body: JSON.stringify(payload)
    });
  },
  partners() {
    return request<PartnerProfile[]>("/api/partner-profiles/");
  },
  today() {
    return request<TodayAction>("/api/today/");
  },
  createPartner(payload: Omit<PartnerProfile, "id">) {
    return request<PartnerProfile>("/api/partner-profiles/", {
      method: "POST",
      body: JSON.stringify(payload)
    });
  },
  createNeed(payload: { partner: number; need: string; preferred_response: string }) {
    return request("/api/emotional-needs/", { method: "POST", body: JSON.stringify(payload) });
  },
  createBurden(payload: {
    partner: number;
    burden: string;
    visible_signal: string;
    what_to_do: string;
    what_not_to_do: string;
    follow_up_date?: string;
  }) {
    return request("/api/silent-burdens/", { method: "POST", body: JSON.stringify(payload) });
  },
  createCheckIn(payload: {
    partner: number;
    question: string;
    private_note: string;
    create_follow_up_due_at?: string;
    create_follow_up_context?: string;
  }) {
    return request("/api/check-ins/", { method: "POST", body: JSON.stringify(payload) });
  },
  followUps() {
    return request<FollowUp[]>("/api/follow-ups/");
  },
  updateFollowUp(id: number, payload: Partial<FollowUp>) {
    return request<FollowUp>(`/api/follow-ups/${id}/`, { method: "PATCH", body: JSON.stringify(payload) });
  },
  notificationPreference() {
    return request<NotificationPreference>("/api/notification-preferences/");
  },
  updateNotificationPreference(payload: Partial<NotificationPreference>) {
    return request<NotificationPreference>("/api/notification-preferences/", {
      method: "PATCH",
      body: JSON.stringify(payload)
    });
  },
  savePushSubscription(payload: { endpoint: string; p256dh: string; auth: string; user_agent?: string }) {
    return request("/api/push-subscriptions/", { method: "POST", body: JSON.stringify(payload) });
  },
  createPresence(payload: { partner: number; duration_minutes: 10 | 15; started_at: string; reflection_note: string }) {
    return request("/api/presence-sessions/", { method: "POST", body: JSON.stringify(payload) });
  },
  createRepair(payload: { partner: number; what_happened: string; what_was_missed: string; repair_script: string }) {
    return request("/api/repair-moments/", { method: "POST", body: JSON.stringify(payload) });
  },
  createWeeklyReview(payload: { partner: number; week_start: string; noticed: string; missed: string; next_actions: string }) {
    return request("/api/weekly-reviews/", { method: "POST", body: JSON.stringify(payload) });
  },
  exportData() {
    return request<Record<string, unknown>>("/api/privacy/export/");
  },
  deleteAccount() {
    return request<void>("/api/privacy/delete/", { method: "DELETE" });
  }
};
