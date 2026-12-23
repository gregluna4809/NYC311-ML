import { LoginLayout } from "./LoginLayout";
import { useEffect, useState, type FormEvent } from "react";
import { Link, Navigate, useLocation } from "react-router";
import { ApiError, post, type Session } from "../api";
import { useSession } from "../Session";
import { Icon, pages } from "../Layout";

// Strip the fragment before BrowserRouter starts. Never persist bearer links.
let secret = "";
if (["/accept", "/reset"].includes(location.pathname)) {
  secret = location.hash.slice(1);
  history.replaceState(null, "", location.pathname);
}

type Mode = "login" | "accept" | "reset" | "password";
const titles = {
  login: "Sign in",
  accept: "Accept invitation",
  reset: "Reset password",
  password: "Change password",
};

export function Access({ mode }: { mode: Mode }) {
  const { user, signIn, signOut, message } = useSession();
  const { state } = useLocation();
  const [error, setError] = useState("");
  const [pending, setPending] = useState(false);
  const [done, setDone] = useState(false);
  const [visible, setVisible] = useState(false);
  useEffect(() => {
    document.title =
      mode === "login"
        ? "Sign in · NYC311 Analytics"
        : titles[mode] + " · NYC311-ML";
  }, [mode]);
  const login = mode === "login";
  const change = mode === "password";
  const link = mode === "reset" || mode === "accept";
  if (login && user) {
    const allowed = [...pages.map((p) => p[0]), "/account", "/admin/users"];
    return (
      <Navigate
        replace
        to={allowed.includes(state?.from) ? state.from : "/overview"}
      />
    );
  }
  async function submit(e: FormEvent<HTMLFormElement>) {
    e.preventDefault();
    const form = new FormData(e.currentTarget);
    const password = form.get("password");
    if (!login && password !== form.get("confirm"))
      return setError("Passwords do not match.");
    setPending(true);
    setError("");
    try {
      if (login)
        signIn(
          await post<Session>("/auth/login", {
            email: form.get("email"),
            password,
          }),
        );
      else if (change) {
        await post("/auth/password", {
          current_password: form.get("current"),
          password,
        });
        signOut("Password updated. Sign in again.");
      } else {
        await post("/auth/" + mode, {
          token: secret,
          password,
          name: form.get("name"),
        });
        if (mode === "reset") window.dispatchEvent(new Event("check-session"));
        secret = "";
        setDone(true);
      }
    } catch (err) {
      setError(
        err instanceof ApiError ? err.message : "Unable to connect. Try again.",
      );
    } finally {
      setPending(false);
    }
  }
  const panel = (
    <section>
      {login ? (
        <>
          <h2>Welcome back</h2>
          <p>Sign in to your analytics workspace.</p>
        </>
      ) : change ? (
        <h2>{titles[mode]}</h2>
      ) : (
        <h1>{titles[mode]}</h1>
      )}
      {done ? (
        <p role="status">
          {mode === "accept" ? "Account activated." : "Password updated."}{" "}
          <Link to="/login">Continue to sign in</Link>
        </p>
      ) : link && !secret ? (
        <p role="alert">
          Open the complete link from your administrator or request a
          replacement.
        </p>
      ) : (
        <>
          {login && message && <p role="status">{message}</p>}
          <form method="post" onSubmit={submit}>
            {login && (
              <label>
                Email
                <input
                  name="email"
                  type="email"
                  autoComplete="username"
                  required
                />
              </label>
            )}
            {mode === "accept" && (
              <label>
                Display name
                <input
                  name="name"
                  autoComplete="name"
                  maxLength={100}
                  required
                />
              </label>
            )}
            {change && (
              <label>
                Current password
                <input
                  type="password"
                  name="current"
                  autoComplete="current-password"
                  required
                />
              </label>
            )}
            <div>
              <label htmlFor="access-password">
                {login ? "Password" : "New password"}
              </label>
              <div className={login ? "login-password" : undefined}>
                <input
                  id="access-password"
                  type={visible ? "text" : "password"}
                  name="password"
                  minLength={login ? 1 : 12}
                  maxLength={256}
                  required
                  autoComplete={login ? "current-password" : "new-password"}
                />
                {login && (
                  <button
                    type="button"
                    aria-controls="access-password"
                    aria-label={visible ? "Hide password" : "Show password"}
                    onClick={() => setVisible((v) => !v)}
                  >
                    <Icon
                      path={
                        "M2 12Q12 -3 22 12Q12 27 2 12 M15 12a3 3 0 1 1-6 0 3 3 0 1 1 6 0" +
                        (visible ? " M3 3l18 18" : "")
                      }
                    />
                  </button>
                )}
              </div>
            </div>
            {!login && (
              <>
                <small>Use 12 to 256 characters.</small>
                <label>
                  Confirm password
                  <input
                    type="password"
                    name="confirm"
                    required
                    autoComplete="new-password"
                  />
                </label>
              </>
            )}
            {error && <div role="alert">{error}</div>}
            <button type="submit" disabled={pending}>
              {pending ? "Please wait…" : titles[mode]}
              {login && !pending && <Icon path="M4 12h16m-7-7 7 7-7 7" />}
            </button>
          </form>
          {login && (
            <p className="login-help">
              <Icon path="M5 10h14v11H5z M8 10V7a4 4 0 0 1 8 0v3 M12 15v2" />
              Contact your administrator for an invitation or a password reset
              link.
            </p>
          )}
        </>
      )}
    </section>
  );
  if (login) return <LoginLayout>{panel}</LoginLayout>;
  if (change)
    return (
      <>
        <h1>Account</h1>
        <p>Manage your sign-in details.</p>
        <div className="grid">
          <section>
            <h2>{user?.name}</h2>
            <p>{user?.email}</p>
            <strong>{user?.role}</strong>
          </section>
          {panel}
        </div>
      </>
    );
  return (
    <div className="entry">
      <div>
        <strong>NYC311-ML</strong>
        {panel}
        {link && !done && <Link to="/login">Back to sign in</Link>}
      </div>
    </div>
  );
}
