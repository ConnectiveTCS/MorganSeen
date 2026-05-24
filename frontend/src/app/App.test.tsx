import { render, screen } from "@testing-library/react";
import userEvent from "@testing-library/user-event";
import { describe, expect, it, vi } from "vitest";

import { App } from "./App";

describe("App", () => {
  it("frames Seen as private presence support", () => {
    render(<App />);

    expect(screen.getByText(/Turn care into presence/i)).toBeInTheDocument();
    expect(screen.getByText(/without scoring your relationship/i)).toBeInTheDocument();
  });

  it("lets the user switch from register to login", async () => {
    vi.spyOn(window.localStorage.__proto__, "getItem").mockReturnValue(null);
    render(<App />);

    await userEvent.click(screen.getByRole("button", { name: /I already have an account/i }));

    expect(screen.getByRole("button", { name: /Sign in/i })).toBeInTheDocument();
  });

  it("shows the guided Today action after loading private data", async () => {
    vi.spyOn(window.localStorage.__proto__, "getItem").mockReturnValue("token");
    vi.stubGlobal(
      "fetch",
      vi.fn((url: string) => {
        const data: Record<string, unknown> = url.includes("today")
          ? { kind: "daily_check_in", verb: "ask", title: "Ask one better question", prompt: "What have you been carrying quietly this week?" }
          : url.includes("notification-preferences")
            ? { id: 1, push_enabled: false, reminder_time: "09:00" }
            : [];
        return Promise.resolve({ ok: true, status: 200, json: () => Promise.resolve(data) });
      })
    );

    render(<App />);

    expect(await screen.findByText(/Ask one better question/i)).toBeInTheDocument();
    expect(screen.getByText(/What have you been carrying quietly this week/i)).toBeInTheDocument();
  });
});
