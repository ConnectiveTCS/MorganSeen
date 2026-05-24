import {
  Bell,
  CalendarClock,
  HeartHandshake,
  MessageCircleQuestion,
  NotebookTabs,
  ShieldCheck,
  Timer,
  Undo2
} from "lucide-react";
import { ChangeEvent, FormEvent, useEffect, useMemo, useState } from "react";

import {
  api,
  clearToken,
  FollowUp,
  getToken,
  NotificationPreference,
  PartnerProfile,
  setToken,
  TodayAction
} from "../lib/api";

const checkInQuestions = [
  "What have you been carrying quietly this week?",
  "Did anything make you feel alone today?",
  "Do you need comfort, help, advice, or quiet presence?"
];

const repairScript =
  "I realise I missed how heavy this has felt for you. I am sorry I made you carry that alone. I want to listen now without defending myself. What have you needed from me that I have not been seeing?";

type Status = { kind: "idle" | "success" | "error"; message: string };
type View = "today" | "profile" | "checkin" | "burdens" | "presence" | "repair" | "review" | "privacy";

function Field(props: {
  label: string;
  value: string;
  onChange: (value: string) => void;
  textarea?: boolean;
  type?: string;
  autoComplete?: string;
}) {
  const inputProps = {
    value: props.value,
    onChange: (event: ChangeEvent<HTMLInputElement | HTMLTextAreaElement>) => props.onChange(event.target.value),
    "aria-label": props.label,
    autoComplete: props.autoComplete
  };
  return (
    <label className="field">
      <span>{props.label}</span>
      {props.textarea ? <textarea {...inputProps} rows={4} /> : <input {...inputProps} type={props.type ?? "text"} />}
    </label>
  );
}

export function App() {
  const [authed, setAuthed] = useState(Boolean(getToken()));
  const [mode, setMode] = useState<"login" | "register">("register");
  const [email, setEmail] = useState("");
  const [password, setPassword] = useState("");
  const [partners, setPartners] = useState<PartnerProfile[]>([]);
  const [selectedPartnerId, setSelectedPartnerId] = useState<number | null>(null);
  const [followUps, setFollowUps] = useState<FollowUp[]>([]);
  const [today, setToday] = useState<TodayAction | null>(null);
  const [preference, setPreference] = useState<NotificationPreference | null>(null);
  const [view, setView] = useState<View>("today");
  const [status, setStatus] = useState<Status>({ kind: "idle", message: "" });

  const selectedPartner = useMemo(
    () => partners.find((partner) => partner.id === selectedPartnerId) ?? partners[0],
    [partners, selectedPartnerId]
  );

  async function refresh() {
    if (!getToken()) return;
    const [partnerData, followUpData, todayData, preferenceData] = await Promise.all([
      api.partners(),
      api.followUps(),
      api.today(),
      api.notificationPreference()
    ]);
    setPartners(partnerData);
    setSelectedPartnerId((current) => current ?? partnerData[0]?.id ?? null);
    setFollowUps(followUpData);
    setToday(todayData);
    setPreference(preferenceData);
  }

  useEffect(() => {
    refresh().catch(() => {
      clearToken();
      setAuthed(false);
    });
  }, [authed]);

  async function submitAuth(event: FormEvent) {
    event.preventDefault();
    try {
      const response = mode === "register" ? await api.register({ email, password }) : await api.login({ email, password });
      setToken(response.token);
      setAuthed(true);
      setView("today");
      setStatus({ kind: "success", message: "Your private workspace is ready." });
    } catch (error) {
      setStatus({
        kind: "error",
        message: error instanceof Error ? error.message : "Sign in could not be completed."
      });
    }
  }

  async function runAction(message: string, action: () => Promise<unknown>) {
    try {
      await action();
      await refresh();
      setStatus({ kind: "success", message });
    } catch (error) {
      setStatus({ kind: "error", message: error instanceof Error ? error.message : "Something needs attention." });
    }
  }

  if (!authed) {
    return (
      <main className="auth-shell">
        <section className="auth-panel">
          <p className="eyebrow">Seen</p>
          <h1>Turn care into presence.</h1>
          <p className="lede">
            A private space to notice, ask, listen, remember, and repair without scoring your relationship or monitoring
            your partner.
          </p>
          <form onSubmit={submitAuth} className="stack">
            <Field label="Email" value={email} onChange={setEmail} type="email" autoComplete="email" />
            <Field
              label="Password"
              value={password}
              onChange={setPassword}
              type="password"
              autoComplete={mode === "register" ? "new-password" : "current-password"}
            />
            <button className="primary" type="submit">
              <ShieldCheck size={18} /> {mode === "register" ? "Create private account" : "Sign in"}
            </button>
          </form>
          <button className="text-button" onClick={() => setMode(mode === "register" ? "login" : "register")}>
            {mode === "register" ? "I already have an account" : "Create a new account"}
          </button>
        </section>
      </main>
    );
  }

  return (
    <main className="app-shell">
      <header className="topbar">
        <div>
          <p className="eyebrow">Seen</p>
          <h1>What is the next caring action?</h1>
        </div>
        <button
          className="icon-button"
          aria-label="Sign out"
          onClick={() => {
            clearToken();
            setAuthed(false);
          }}
        >
          <Undo2 size={19} />
        </button>
      </header>

      <nav className="nav-tabs" aria-label="Seen workflows">
        {[
          ["today", "Today"],
          ["profile", "Profile"],
          ["checkin", "Check-in"],
          ["burdens", "Notice"],
          ["presence", "Listen"],
          ["repair", "Repair"],
          ["review", "Review"],
          ["privacy", "Privacy"]
        ].map(([key, label]) => (
          <button key={key} className={view === key ? "active" : ""} onClick={() => setView(key as View)}>
            {label}
          </button>
        ))}
      </nav>

      {status.message ? <p className={`status ${status.kind}`}>{status.message}</p> : null}

      <section className="guided-workspace">
        {view === "today" ? (
          <TodayCard today={today} setView={setView} runAction={runAction} />
        ) : (
          <>
            {view === "profile" ? (
              <PartnerCard
                partners={partners}
                selectedPartner={selectedPartner}
                setSelectedPartnerId={setSelectedPartnerId}
                runAction={runAction}
              />
            ) : null}
            {selectedPartner && view === "checkin" ? <CheckInCard partner={selectedPartner} runAction={runAction} /> : null}
            {selectedPartner && view === "burdens" ? <BurdenCard partner={selectedPartner} runAction={runAction} /> : null}
            {view === "burdens" ? <FollowUpCard followUps={followUps} runAction={runAction} /> : null}
            {selectedPartner && view === "presence" ? <PresenceCard partner={selectedPartner} runAction={runAction} /> : null}
            {selectedPartner && view === "repair" ? <RepairCard partner={selectedPartner} runAction={runAction} /> : null}
            {selectedPartner && view === "review" ? <WeeklyReviewCard partner={selectedPartner} runAction={runAction} /> : null}
            {view === "privacy" ? (
              <PrivacyCard
                preference={preference}
                runAction={runAction}
                onDeleted={() => {
                  clearToken();
                  setAuthed(false);
                }}
              />
            ) : null}
          </>
        )}
      </section>
    </main>
  );
}

function TodayCard(props: {
  today: TodayAction | null;
  setView: (view: View) => void;
  runAction: (message: string, action: () => Promise<unknown>) => Promise<void>;
}) {
  if (!props.today) {
    return (
      <section className="panel today-card">
        <p className="eyebrow">Today</p>
        <h2>Loading your next caring action</h2>
      </section>
    );
  }

  const action = props.today;
  const openViewByKind: Record<TodayAction["kind"], View> = {
    create_partner: "profile",
    overdue_follow_up: "burdens",
    due_follow_up: "burdens",
    daily_check_in: "checkin",
    presence_mode: "presence",
    repair_reflection: "repair",
    weekly_review: "review",
    steady_presence: "presence"
  };

  return (
    <section className="panel today-card">
      <p className="eyebrow">Today · {action.verb}</p>
      <h2>{action.title}</h2>
      <p className="today-prompt">{action.prompt}</p>
      {action.follow_up ? (
        <article className="follow-item">
          <p>{action.follow_up.context}</p>
          <small>{new Date(action.follow_up.due_at).toLocaleString()}</small>
          <div className="button-row">
            <button
              className="primary"
              onClick={() =>
                props.runAction("Follow-up completed.", () =>
                  api.updateFollowUp(action.follow_up!.id, { completed_at: new Date().toISOString() })
                )
              }
            >
              Complete
            </button>
            <SnoozeButtons followUp={action.follow_up} runAction={props.runAction} />
          </div>
        </article>
      ) : (
        <button className="primary" onClick={() => props.setView(openViewByKind[action.kind])}>
          Open this flow
        </button>
      )}
    </section>
  );
}

function SnoozeButtons(props: {
  followUp: FollowUp;
  runAction: (message: string, action: () => Promise<unknown>) => Promise<void>;
}) {
  function snooze(days: number) {
    const snoozedUntil = new Date(Date.now() + days * 86400000).toISOString();
    return props.runAction(`Snoozed for ${days === 1 ? "tomorrow" : "3 days"}.`, () =>
      api.updateFollowUp(props.followUp.id, { snoozed_until: snoozedUntil })
    );
  }
  return (
    <>
      <button className="secondary" onClick={() => snooze(1)}>
        Snooze until tomorrow
      </button>
      <button className="secondary" onClick={() => snooze(3)}>
        Snooze 3 days
      </button>
    </>
  );
}

function PartnerCard(props: {
  partners: PartnerProfile[];
  selectedPartner?: PartnerProfile;
  setSelectedPartnerId: (id: number) => void;
  runAction: (message: string, action: () => Promise<unknown>) => Promise<void>;
}) {
  const [name, setName] = useState("");
  const [context, setContext] = useState("");
  const [preferences, setPreferences] = useState("");
  const [need, setNeed] = useState("");
  const [response, setResponse] = useState("");

  return (
    <section className="panel">
      <h2><NotebookTabs size={20} /> Partner profile</h2>
      {props.partners.length ? (
        <label className="field">
          <span>Private profile</span>
          <select value={props.selectedPartner?.id} onChange={(event) => props.setSelectedPartnerId(Number(event.target.value))}>
            {props.partners.map((partner) => (
              <option key={partner.id} value={partner.id}>{partner.name}</option>
            ))}
          </select>
        </label>
      ) : null}
      <form
        className="stack"
        onSubmit={(event) => {
          event.preventDefault();
          props.runAction("Partner context saved.", () =>
            api.createPartner({ name, relationship_context: context, attention_preferences: preferences })
          );
        }}
      >
        <Field label="Name" value={name} onChange={setName} />
        <Field label="What helps them feel seen?" value={preferences} onChange={setPreferences} textarea />
        <Field label="Helpful context" value={context} onChange={setContext} textarea />
        <button className="primary" type="submit">Save profile</button>
      </form>
      {props.selectedPartner ? (
        <form
          className="stack subtle-form"
          onSubmit={(event) => {
            event.preventDefault();
            props.runAction("Emotional need saved.", () =>
              api.createNeed({ partner: props.selectedPartner!.id, need, preferred_response: response })
            );
          }}
        >
          <Field label="Recurring emotional need" value={need} onChange={setNeed} />
          <Field label="What response usually helps?" value={response} onChange={setResponse} textarea />
          <button className="secondary" type="submit">Add need</button>
        </form>
      ) : null}
    </section>
  );
}

function CheckInCard(props: { partner: PartnerProfile; runAction: (message: string, action: () => Promise<unknown>) => Promise<void> }) {
  const [question, setQuestion] = useState(checkInQuestions[0]);
  const [note, setNote] = useState("");
  const [followUpContext, setFollowUpContext] = useState("");
  return (
    <section className="panel">
      <h2><MessageCircleQuestion size={20} /> Daily check-in</h2>
      <form
        className="stack"
        onSubmit={(event) => {
          event.preventDefault();
          props.runAction("Check-in saved.", () =>
            api.createCheckIn({
              partner: props.partner.id,
              question,
              private_note: note,
              ...(followUpContext
                ? { create_follow_up_context: followUpContext, create_follow_up_due_at: new Date(Date.now() + 86400000).toISOString() }
                : {})
            })
          );
        }}
      >
        <label className="field">
          <span>Question to ask</span>
          <select value={question} onChange={(event) => setQuestion(event.target.value)}>
            {checkInQuestions.map((item) => <option key={item}>{item}</option>)}
          </select>
        </label>
        <Field label="Private note after listening" value={note} onChange={setNote} textarea />
        <Field label="Optional follow-up for tomorrow" value={followUpContext} onChange={setFollowUpContext} />
        <button className="primary" type="submit">Save check-in</button>
      </form>
    </section>
  );
}

function BurdenCard(props: { partner: PartnerProfile; runAction: (message: string, action: () => Promise<unknown>) => Promise<void> }) {
  const [burden, setBurden] = useState("");
  const [signal, setSignal] = useState("");
  const [doThis, setDoThis] = useState("");
  const [avoid, setAvoid] = useState("");
  return (
    <section className="panel">
      <h2><HeartHandshake size={20} /> Silent burden</h2>
      <form
        className="stack"
        onSubmit={(event) => {
          event.preventDefault();
          props.runAction("Silent burden saved.", () =>
            api.createBurden({
              partner: props.partner.id,
              burden,
              visible_signal: signal,
              what_to_do: doThis,
              what_not_to_do: avoid
            })
          );
        }}
      >
        <Field label="What might they be carrying quietly?" value={burden} onChange={setBurden} textarea />
        <Field label="What signal should I notice?" value={signal} onChange={setSignal} textarea />
        <Field label="What should I do?" value={doThis} onChange={setDoThis} textarea />
        <Field label="What should I avoid?" value={avoid} onChange={setAvoid} textarea />
        <button className="primary" type="submit">Save burden</button>
      </form>
    </section>
  );
}

function FollowUpCard(props: { followUps: FollowUp[]; runAction: (message: string, action: () => Promise<unknown>) => Promise<void> }) {
  return (
    <section className="panel">
      <h2><CalendarClock size={20} /> Follow-ups</h2>
      <div className="follow-list">
        {props.followUps.length ? props.followUps.map((item) => (
          <article key={item.id} className="follow-item">
            <p>{item.context}</p>
            <small>{new Date(item.due_at).toLocaleString()}</small>
            <div className="button-row">
              <button className="primary" onClick={() => props.runAction("Follow-up completed.", () => api.updateFollowUp(item.id, { completed_at: new Date().toISOString() }))}>
                Complete
              </button>
              <SnoozeButtons followUp={item} runAction={props.runAction} />
            </div>
          </article>
        )) : <p className="muted">No active follow-ups yet.</p>}
      </div>
    </section>
  );
}

function PresenceCard(props: { partner: PartnerProfile; runAction: (message: string, action: () => Promise<unknown>) => Promise<void> }) {
  const [duration, setDuration] = useState<10 | 15>(15);
  const [reflection, setReflection] = useState("");
  return (
    <section className="panel presence">
      <h2><Timer size={20} /> Presence Mode</h2>
      <p>For the next {duration} minutes, your only job is to help them feel safe, heard, and not alone.</p>
      <div className="segmented">
        <button className={duration === 10 ? "active" : ""} onClick={() => setDuration(10)}>10 min</button>
        <button className={duration === 15 ? "active" : ""} onClick={() => setDuration(15)}>15 min</button>
      </div>
      <Field label="Reflection after listening" value={reflection} onChange={setReflection} textarea />
      <button className="primary" onClick={() => props.runAction("Presence session saved.", () => api.createPresence({ partner: props.partner.id, duration_minutes: duration, started_at: new Date().toISOString(), reflection_note: reflection }))}>
        Start session
      </button>
    </section>
  );
}

function RepairCard(props: { partner: PartnerProfile; runAction: (message: string, action: () => Promise<unknown>) => Promise<void> }) {
  const [happened, setHappened] = useState("");
  const [missed, setMissed] = useState("");
  const [script, setScript] = useState(repairScript);
  return (
    <section className="panel">
      <h2><Undo2 size={20} /> Repair</h2>
      <Field label="What happened?" value={happened} onChange={setHappened} textarea />
      <Field label="What did I miss?" value={missed} onChange={setMissed} textarea />
      <Field label="Repair words" value={script} onChange={setScript} textarea />
      <button className="primary" onClick={() => props.runAction("Repair moment saved.", () => api.createRepair({ partner: props.partner.id, what_happened: happened, what_was_missed: missed, repair_script: script }))}>
        Save repair
      </button>
    </section>
  );
}

function WeeklyReviewCard(props: { partner: PartnerProfile; runAction: (message: string, action: () => Promise<unknown>) => Promise<void> }) {
  const [noticed, setNoticed] = useState("");
  const [missed, setMissed] = useState("");
  const [next, setNext] = useState("");
  return (
    <section className="panel">
      <h2>Weekly review</h2>
      <Field label="What did I notice?" value={noticed} onChange={setNoticed} textarea />
      <Field label="Where did I miss a moment?" value={missed} onChange={setMissed} textarea />
      <Field label="What will I do next week?" value={next} onChange={setNext} textarea />
      <button className="primary" onClick={() => props.runAction("Weekly review saved.", () => api.createWeeklyReview({ partner: props.partner.id, week_start: new Date().toISOString().slice(0, 10), noticed, missed, next_actions: next }))}>
        Save review
      </button>
    </section>
  );
}

function PrivacyCard(props: {
  preference: NotificationPreference | null;
  runAction: (message: string, action: () => Promise<unknown>) => Promise<void>;
  onDeleted: () => void;
}) {
  return (
    <section className="panel privacy">
      <h2><ShieldCheck size={20} /> Privacy controls</h2>
      <p>Exports include your private notes. Push reminders stay generic and never include names or emotional details.</p>
      <NotificationSettings preference={props.preference} runAction={props.runAction} />
      <button className="secondary" onClick={() => props.runAction("Export prepared in the API response.", () => api.exportData())}>Export my data</button>
      <button
        className="danger"
        onClick={() => props.runAction("Account deleted.", async () => {
          await api.deleteAccount();
          props.onDeleted();
        })}
      >
        Delete my account
      </button>
    </section>
  );
}

function NotificationSettings(props: {
  preference: NotificationPreference | null;
  runAction: (message: string, action: () => Promise<unknown>) => Promise<void>;
}) {
  const [permission, setPermission] = useState(typeof Notification === "undefined" ? "unsupported" : Notification.permission);
  const enabled = Boolean(props.preference?.push_enabled);

  async function enablePush() {
    if (!("Notification" in window) || !("serviceWorker" in navigator) || !("PushManager" in window)) {
      throw new Error("This browser does not support PWA push notifications.");
    }
    const publicKey = import.meta.env.VITE_WEB_PUSH_VAPID_PUBLIC_KEY;
    if (!publicKey || publicKey.includes("replace-with")) {
      throw new Error("Add VITE_WEB_PUSH_VAPID_PUBLIC_KEY before enabling browser push.");
    }
    const result = await Notification.requestPermission();
    setPermission(result);
    if (result !== "granted") {
      throw new Error("Browser permission was not granted.");
    }
    const registration = await navigator.serviceWorker.ready;
    const subscription = await registration.pushManager.subscribe({
      userVisibleOnly: true,
      applicationServerKey: urlBase64ToUint8Array(publicKey)
    });
    const json = subscription.toJSON();
    if (!json.endpoint || !json.keys?.p256dh || !json.keys?.auth) {
      throw new Error("Browser push subscription was incomplete.");
    }
    await api.savePushSubscription({
      endpoint: json.endpoint,
      p256dh: json.keys.p256dh,
      auth: json.keys.auth,
      user_agent: navigator.userAgent
    });
    await api.updateNotificationPreference({ push_enabled: true });
  }

  return (
    <div className="notification-settings">
      <h3><Bell size={18} /> Generic reminders</h3>
      <p>
        Status: {permission}. Reminder text is always generic: “A follow-up is ready when you have a moment.”
      </p>
      <div className="button-row">
        <button className="primary" onClick={() => props.runAction("Generic push reminders enabled.", enablePush)}>
          Enable push reminders
        </button>
        <button
          className="secondary"
          disabled={!enabled}
          onClick={() => props.runAction("Push reminders disabled.", () => api.updateNotificationPreference({ push_enabled: false }))}
        >
          Disable reminders
        </button>
      </div>
    </div>
  );
}

function urlBase64ToUint8Array(value: string) {
  const padding = "=".repeat((4 - (value.length % 4)) % 4);
  const base64 = (value + padding).replace(/-/g, "+").replace(/_/g, "/");
  const rawData = window.atob(base64);
  return Uint8Array.from([...rawData].map((char) => char.charCodeAt(0)));
}
