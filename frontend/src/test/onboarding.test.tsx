import { afterEach, beforeEach, describe, expect, it, vi } from "vitest";
import { fireEvent, screen, waitFor } from "@testing-library/react";
import LoginPage from "@/screens/LoginPage";
import Onboarding from "@/components/chat/Onboarding";
import ChatInput from "@/components/chat/ChatInput";
import { renderApp } from "./render";
import { fetchWhileApiWakes } from "@/lib/api";

type Handler = (url: string, init?: RequestInit) => { status?: number; body: unknown };

function mockFetch(handler: Handler) {
  const calls: Array<{ url: string; init?: RequestInit }> = [];
  vi.stubGlobal(
    "fetch",
    vi.fn(async (input: RequestInfo | URL, init?: RequestInit) => {
      const url = String(input);
      calls.push({ url, init });
      const { status = 200, body } = handler(url, init);
      return new Response(JSON.stringify(body), { status, headers: { "Content-Type": "application/json" } });
    }),
  );
  return calls;
}

afterEach(() => {
  vi.unstubAllGlobals();
});

describe("continue screen (one step for sign-in and sign-up)", () => {
  it("asks only for an e-mail and a password, with password-manager hints", () => {
    renderApp(<LoginPage />, { route: "/login" });
    const email = screen.getByLabelText("Sabancı e-postası");
    expect(email).toHaveAttribute("autocomplete", "username webauthn");
    expect(email).toHaveAttribute("type", "email");
    // Nothing remembered on this device: probably a first visit, so offer a new password.
    expect(screen.getByLabelText("Şifre")).toHaveAttribute("autocomplete", "new-password");
    expect(screen.queryByLabelText(/Ad Soyad|Full name/i)).toBeNull();
    expect(screen.queryByRole("checkbox")).toBeNull();
    expect(screen.getByRole("link", { name: "gizlilik ilkelerini" })).toHaveAttribute("href", "/course-review-policy");
  });

  it("validates inline before calling the server", () => {
    const calls = mockFetch(() => ({ body: {} }));
    renderApp(<LoginPage />, { route: "/login" });
    fireEvent.click(screen.getByRole("button", { name: /Devam et/ }));
    const alerts = screen.getAllByRole("alert").map((node) => node.textContent);
    expect(alerts).toEqual(["E-posta adresin eksik.", "Şifren eksik."]);
    expect(screen.getByLabelText("Sabancı e-postası")).toHaveAttribute("aria-invalid", "true");
    expect(calls.filter((call) => call.url.endsWith("/auth/continue"))).toHaveLength(0);
  });

  it("creates or signs in through /auth/continue and remembers the address", async () => {
    const calls = mockFetch(() => ({
      body: {
        username: "ada@sabanciuniv.edu",
        role: "student",
        access_token: "tok",
        token_type: "bearer",
        expires_at: Date.now() / 1000 + 3600,
        created: true,
      },
    }));
    renderApp(<LoginPage />, { route: "/login" });
    fireEvent.change(screen.getByLabelText("Sabancı e-postası"), { target: { value: " Ada@SabanciUniv.edu " } });
    fireEvent.change(screen.getByLabelText("Şifre"), { target: { value: "maple-river-lantern" } });
    fireEvent.click(screen.getByRole("button", { name: /Devam et/ }));
    await waitFor(() => expect(localStorage.getItem("advisu-last-identifier")).toBe("ada@sabanciuniv.edu"));
    const continueCalls = calls.filter((call) => call.url.endsWith("/auth/continue"));
    expect(continueCalls).toHaveLength(1);
    expect(JSON.parse(String(continueCalls[0].init?.body))).toEqual({
      identifier: "Ada@SabanciUniv.edu",
      password: "maple-river-lantern",
      language: "tr",
    });
    expect(JSON.parse(localStorage.getItem("su-gpt-auth")!).username).toBe("ada@sabanciuniv.edu");
  });

  it("shows server refusals next to the field they concern", async () => {
    mockFetch(() => ({
      status: 403,
      body: { detail: { code: "auth.domain_not_allowed", message: "Yeni hesap için Sabancı Üniversitesi e-posta adresi gerekiyor." } },
    }));
    renderApp(<LoginPage />, { route: "/login" });
    fireEvent.change(screen.getByLabelText("Sabancı e-postası"), { target: { value: "x@gmail.com" } });
    fireEvent.change(screen.getByLabelText("Şifre"), { target: { value: "maple-river-lantern" } });
    fireEvent.click(screen.getByRole("button", { name: /Devam et/ }));
    expect(await screen.findByRole("alert")).toHaveTextContent("Sabancı Üniversitesi e-posta");
    expect(screen.getByLabelText("Sabancı e-postası")).toHaveAttribute("aria-invalid", "true");
    expect(screen.getByLabelText("Şifre")).toHaveAttribute("aria-invalid", "false");
  });

  it("offers the saved password to a returning address", () => {
    localStorage.setItem("advisu-last-identifier", "ada@sabanciuniv.edu");
    renderApp(<LoginPage />, { route: "/login" });
    expect(screen.getByLabelText("Sabancı e-postası")).toHaveValue("ada@sabanciuniv.edu");
    expect(screen.getByLabelText("Şifre")).toHaveAttribute("autocomplete", "current-password");
  });
});

describe("chat onboarding", () => {
  const majors = ["202401", "202501", "202301", "202201"].flatMap((term) =>
    ["CS", "ECON"].map((program) => ({
      program,
      degree_code: `BS${program}`,
      program_name: `${program} Undergraduate Program`,
      program_type: "major",
      curriculum_term: term,
      admit_term_label: `Fall ${term.slice(0, 4)}-${Number(term.slice(0, 4)) + 1}`,
      total_min_su_credits: 125,
      is_minor: false,
    })),
  );

  beforeEach(() => {
    localStorage.setItem("advisu-locale", "tr");
  });

  it("asks program, entry term and transcript as chat turns, then offers the four main questions", async () => {
    const calls = mockFetch((url) => {
      if (url.includes("/curricula")) return { body: { programs: ["CS", "ECON"], majors, minors: [] } };
      if (url.includes("/profile")) return { body: { profile: { major: "CS", curriculum_term: "202401" } } };
      return { body: {} };
    });
    const onSend = vi.fn();
    const onProfileSaved = vi.fn();
    renderApp(
      <Onboarding username="ada.lovelace@sabanciuniv.edu" onSend={onSend} onProfileSaved={onProfileSaved} onDismiss={() => {}} />,
      { role: "student" },
    );
    expect(screen.getByText(/Merhaba, Ada!/)).toBeInTheDocument();
    expect(screen.getByText("Adım 1/3")).toBeInTheDocument();

    fireEvent.click(await screen.findByRole("button", { name: /Bilgisayar Bilimi ve Mühendisliği/ }));
    expect(screen.getByText("Güzel. Hangi dönem başladın?")).toBeInTheDocument();
    const terms = screen.getAllByRole("button", { name: /^Güz 20/ });
    expect(terms.map((node) => node.textContent)).toEqual(["Güz 2025-2026", "Güz 2024-2025", "Güz 2023-2024", "Güz 2022-2023"]);

    fireEvent.click(screen.getByRole("button", { name: "Güz 2024-2025" }));
    await waitFor(() => expect(onProfileSaved).toHaveBeenCalled());
    const put = calls.find((call) => call.init?.method === "PUT")!;
    expect(put.url).toMatch(/\/users\/ada\.lovelace%40sabanciuniv\.edu\/profile$/);
    expect(JSON.parse(String(put.init?.body))).toEqual({ major: "CS", degree_code: "BSCS", curriculum_term: "202401" });
    expect(screen.getByText("Adım 3/3")).toBeInTheDocument();
    expect(screen.getByText("Transkriptini ekle")).toBeInTheDocument();

    fireEvent.click(screen.getByRole("button", { name: "Şimdilik geç" }));
    const starters = screen.getAllByRole("button", { name: /kaldı|alayım|almalıyım|yükseltebilirim/ });
    expect(starters).toHaveLength(4);
    fireEvent.click(starters[0]);
    expect(onSend).toHaveBeenCalledWith("Mezuniyete ne kadar kaldı?");
    // Deterministic UI only: no question was sent to the answer endpoints.
    expect(calls.some((call) => call.url.includes("/ask"))).toBe(false);
  });

  it("lets a student whose program is missing continue without a profile", async () => {
    mockFetch(() => ({ body: { programs: ["CS"], majors, minors: [] } }));
    const onProfileSaved = vi.fn();
    renderApp(<Onboarding username="student" onSend={() => {}} onProfileSaved={onProfileSaved} onDismiss={() => {}} />);
    // 2 programs + "not listed" = 3 options; the odd last one spans the row.
    const unlisted = await screen.findByRole("button", { name: /Programım listede yok/ });
    expect(unlisted.className).toContain("[&:last-child:nth-child(odd)]:col-span-2");
    fireEvent.click(unlisted);
    expect(screen.getByText(/genel sorularını yanıtlayabilirim/)).toBeInTheDocument();
    expect(screen.getAllByRole("button", { name: /kaldı|alayım|almalıyım/ })).toHaveLength(3);
    expect(onProfileSaved).not.toHaveBeenCalled();
  });
});

describe("chat composer", () => {
  it("always shows the calm fallibility note, on phones too", () => {
    renderApp(<ChatInput onSend={() => {}} />);
    const note = screen.getByText("adviSU hata yapabilir. Önemli kararlardan önce akademik danışmanınla teyit et.");
    expect(note.className).not.toContain("hidden");
  });
});

describe("sign-in while the hosted API wakes up", () => {
  const fast = { attemptMs: 50, totalMs: 1_000, pauseMs: 5 };

  it("sends the request again after a network failure or a host 503", async () => {
    let n = 0;
    vi.stubGlobal(
      "fetch",
      vi.fn(async () => {
        n += 1;
        if (n === 1) throw new TypeError("Failed to fetch");
        if (n === 2) return new Response("", { status: 503 });
        return new Response("{}", { status: 200 });
      }),
    );
    const res = await fetchWhileApiWakes("https://api.test/auth/continue", { method: "POST" }, fast);
    expect(res.status).toBe(200);
    expect(n).toBe(3);
  });

  it("cuts off a request that hangs and tries again", async () => {
    let n = 0;
    vi.stubGlobal(
      "fetch",
      vi.fn((_url: string, init?: RequestInit) => {
        n += 1;
        if (n === 1) {
          return new Promise<Response>((_resolve, reject) => {
            init?.signal?.addEventListener("abort", () => reject(new DOMException("aborted", "AbortError")));
          });
        }
        return Promise.resolve(new Response("{}", { status: 200 }));
      }),
    );
    const res = await fetchWhileApiWakes("https://api.test/auth/continue", { method: "POST" }, fast);
    expect(res.status).toBe(200);
    expect(n).toBe(2);
  });

  it("returns a refusal at once and gives up after the time limit", async () => {
    vi.stubGlobal("fetch", vi.fn(async () => new Response("{}", { status: 401 })));
    expect((await fetchWhileApiWakes("https://api.test/x", {}, fast)).status).toBe(401);
    expect(fetch).toHaveBeenCalledTimes(1);

    vi.stubGlobal("fetch", vi.fn(async () => { throw new TypeError("Failed to fetch"); }));
    await expect(fetchWhileApiWakes("https://api.test/x", {}, { attemptMs: 20, totalMs: 60, pauseMs: 5 })).rejects.toThrow("Failed to fetch");
  });

  it("tells the student the server is waking when sign-in takes a while, then finishes", async () => {
    vi.useFakeTimers({ shouldAdvanceTime: true });
    try {
      let release: (value: Response) => void = () => {};
      vi.stubGlobal(
        "fetch",
        vi.fn((url: string) => {
          if (String(url).endsWith("/test")) return Promise.resolve(new Response("{}", { status: 200 }));
          return new Promise<Response>((resolve) => {
            release = resolve;
          });
        }),
      );
      renderApp(<LoginPage />, { route: "/login" });
      fireEvent.change(screen.getByLabelText("Sabancı e-postası"), { target: { value: "ada@sabanciuniv.edu" } });
      fireEvent.change(screen.getByLabelText("Şifre"), { target: { value: "maple-river-lantern" } });
      fireEvent.click(screen.getByRole("button", { name: /Devam et/ }));
      expect(screen.queryByText(/Sunucu uyanıyor/)).toBeNull();
      await vi.advanceTimersByTimeAsync(5_500);
      expect(screen.getByRole("status")).toHaveTextContent("Sunucu uyanıyor");
      release(
        new Response(
          JSON.stringify({ username: "ada@sabanciuniv.edu", role: "student", access_token: "tok", expires_at: Date.now() / 1000 + 3600, created: false }),
          { status: 200 },
        ),
      );
      await waitFor(() => expect(localStorage.getItem("advisu-last-identifier")).toBe("ada@sabanciuniv.edu"));
    } finally {
      vi.useRealTimers();
    }
  });
});
