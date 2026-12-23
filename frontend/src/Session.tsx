import {
  createContext,
  useContext,
  useEffect,
  useState,
  type ReactNode,
} from "react";
import { Navigate, Outlet, useLocation } from "react-router";
import { ApiError, post, request, type Session } from "./api";

type State = {
  user: Session | null;
  message: string;
  signIn: (user: Session) => void;
  signOut: (message?: string) => void;
};
const Context = createContext<State | null>(null);
export function useSession() {
  return useContext(Context)!;
}

export function SessionProvider({ children }: { children: ReactNode }) {
  const [user, setUser] = useState<Session | null>();
  const [message, setMessage] = useState("");
  const [failed, setFailed] = useState(false);
  function signOut(reason = "") {
    setMessage(reason);
    setUser(null);
  }
  function signIn(next: Session) {
    setMessage("");
    setUser(next);
  }
  useEffect(() => {
    let active = true;
    let checkId = 0;
    const expire = () => signOut("Your session ended. Please sign in again.");
    async function check() {
      const id = ++checkId;
      try {
        const next = await request<Session>("/auth/me");
        if (active && id === checkId) setUser(next);
      } catch (error) {
        if (!active || id !== checkId) return;
        if (error instanceof ApiError && error.status === 401) {
          if (user) expire();
          else setUser(null);
        } else if (user === undefined) setFailed(true);
      }
    }
    if (user === undefined) void check();
    window.addEventListener("signed-out", expire);
    if (user) {
      window.addEventListener("focus", check);
      window.addEventListener("check-session", check);
    }
    const poll = user ? window.setInterval(check, 30000) : undefined;
    const timeout = user
      ? window.setTimeout(
          expire,
          Math.min(
            2147483647,
            Math.max(0, Date.parse(user.expires_at) - Date.now()),
          ),
        )
      : undefined;
    return () => {
      active = false;
      window.clearTimeout(timeout);
      window.clearInterval(poll);
      window.removeEventListener("focus", check);
      window.removeEventListener("check-session", check);
      window.removeEventListener("signed-out", expire);
    };
  }, [user]);
  if (user === undefined)
    return (
      <div className="entry">
        {failed ? (
          <section role="alert">
            Unable to check your session.{" "}
            <button onClick={() => location.reload()}>Retry</button>
          </section>
        ) : (
          <section role="status">Checking your session…</section>
        )}
      </div>
    );
  return (
    <Context.Provider value={{ user, message, signIn, signOut }}>
      {children}
    </Context.Provider>
  );
}

export function Guard() {
  const { user } = useSession();
  const { pathname } = useLocation();
  return user ? (
    <Outlet key={user.id} />
  ) : (
    <Navigate replace to="/login" state={{ from: pathname }} />
  );
}

export function Logout() {
  const { signOut } = useSession();
  const [failed, setFailed] = useState(false);
  return (
    <>
      <button
        onClick={async () => {
          try {
            await post("/auth/logout");
            signOut("You’re signed out.");
          } catch {
            setFailed(true);
          }
        }}
      >
        Sign out
      </button>
      {failed && <p role="alert">Couldn’t sign out. Try again.</p>}
    </>
  );
}
