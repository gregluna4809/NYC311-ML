import { useEffect, useState } from "react";
import { Navigate } from "react-router";
import { ApiError, post, request, type Directory, type Delivery } from "../api";
import { useSession } from "../Session";

export function Users() {
  const { user } = useSession();
  if (user?.role !== "Admin") return <Navigate replace to="/overview" />;
  return <DirectoryPanel />;
}

function DirectoryPanel() {
  const [directory, setDirectory] = useState<Directory>();
  const [delivery, setDelivery] = useState<Delivery & { email: string }>();
  const [error, setError] = useState("");
  const [busy, setBusy] = useState(false);
  const [revision, refresh] = useState(0);
  const [copied, setCopied] = useState(false);
  useEffect(() => {
    const reload = () => refresh((r) => r + 1);
    window.addEventListener("focus", reload);
    return () => window.removeEventListener("focus", reload);
  }, []);
  useEffect(() => {
    const controller = new AbortController();
    request<Directory>("/admin/users", { signal: controller.signal })
      .then(setDirectory)
      .catch(() => {
        if (!controller.signal.aborted)
          setError("Couldn’t load accounts. Try refreshing.");
      });
    return () => controller.abort();
  }, [revision]);
  async function act(path: string, body: unknown, email?: string) {
    setBusy(true);
    setError("");
    setDelivery(undefined);
    setCopied(false);
    try {
      const result = await post<Delivery>("/admin/" + path, body);
      if (email) setDelivery({ ...result, email });
      window.dispatchEvent(new Event("check-session"));
      refresh((r) => r + 1);
    } catch (err) {
      setError(
        err instanceof ApiError
          ? err.message
          : "Request failed. Please try again.",
      );
    } finally {
      setBusy(false);
      window.scrollTo(0, 0);
    }
  }
  return (
    <>
      <div className="row">
        <h1>Users</h1>
        <button className="secondary" onClick={() => refresh((r) => r + 1)}>
          Refresh users
        </button>
      </div>
      <p>Manage account access and deliver private links manually.</p>
      {error && (
        <p role="alert">
          {error}{" "}
          <button
            onClick={() => {
              setError("");
              refresh((r) => r + 1);
            }}
          >
            Refresh
          </button>
        </p>
      )}
      {delivery && (
        <section className="delivery" role="status">
          <h2>Private link for {delivery.email}</h2>
          <p>
            Send securely to this recipient only. This link is shown once and
            expires {new Date(delivery.expires_at).toLocaleString()}.
          </p>
          <input
            aria-label="Private link"
            readOnly
            value={delivery.link}
            onFocus={(e) => e.target.select()}
          />
          <div className="actions">
            <button
              onClick={async () => {
                try {
                  await navigator.clipboard.writeText(delivery.link);
                  setCopied(true);
                } catch {
                  setError("Select the link and copy it manually.");
                }
              }}
            >
              {copied ? "Copied" : "Copy link"}
            </button>
            <button
              className="secondary"
              onClick={() => setDelivery(undefined)}
            >
              Dismiss
            </button>
          </div>
        </section>
      )}
      <section>
        <h2>Invite a user</h2>
        <form
          className="invite"
          onSubmit={(e) => {
            e.preventDefault();
            const data = new FormData(e.currentTarget);
            const email = String(data.get("email"));
            void act("invites", { email, role: data.get("role") }, email);
          }}
        >
          <label>
            Email
            <input name="email" type="email" required />
          </label>
          <label>
            Role
            <select name="role">
              <option>Analyst</option>
              <option>Admin</option>
            </select>
          </label>
          <button disabled={busy}>Create invitation</button>
        </form>
        <p>A new invitation replaces any pending link for this email.</p>
      </section>
      {!directory && !error && <p role="status">Loading users…</p>}
      {directory && (
        <>
          <section>
            <h2>Pending invitations</h2>
            {!directory.invites.length && <p>No pending invitations.</p>}
            {directory.invites.map((i) => (
              <div key={i.id} className="person">
                <div>
                  <b>{i.email}</b>
                  <div>
                    {i.role} · Expires {new Date(i.expires_at).toLocaleString()}
                  </div>
                </div>
                <div className="actions">
                  <button
                    disabled={busy}
                    onClick={() =>
                      act("invites", { email: i.email, role: i.role }, i.email)
                    }
                  >
                    Replace
                  </button>
                  <button
                    disabled={busy}
                    className="secondary"
                    onClick={() => act("invites/" + i.id + "/revoke", {})}
                  >
                    Revoke
                  </button>
                </div>
              </div>
            ))}
          </section>
          <section>
            <h2>Accounts</h2>
            {directory.users.map((u) => (
              <div key={u.id} className="person">
                <div>
                  <b>{u.name}</b> · {u.active ? "Active" : "Inactive"}
                  <div>{u.email}</div>
                </div>
                <div className="actions">
                  <select
                    aria-label={"Role for " + u.email}
                    disabled={busy}
                    value={u.role}
                    onChange={(e) =>
                      act("users/" + u.id, { role: e.target.value })
                    }
                  >
                    <option>Analyst</option>
                    <option>Admin</option>
                  </select>
                  <button
                    disabled={busy}
                    className="secondary"
                    onClick={() => {
                      if (
                        !u.active ||
                        confirm(
                          "Deactivate " +
                            u.email +
                            " and end all their sessions?",
                        )
                      )
                        void act("users/" + u.id, { active: !u.active });
                    }}
                  >
                    {u.active ? "Deactivate" : "Reactivate"}
                  </button>
                  {u.active && (
                    <button
                      disabled={busy}
                      onClick={() =>
                        act("users/" + u.id + "/reset", {}, u.email)
                      }
                    >
                      Reset link
                    </button>
                  )}
                </div>
              </div>
            ))}
          </section>
        </>
      )}
    </>
  );
}
