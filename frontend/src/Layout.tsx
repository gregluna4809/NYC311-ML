import { Logout, useSession } from "./Session";
import { useEffect, useRef, useState } from "react";
import { NavLink, Outlet, useLocation } from "react-router";

export const pages = [
  [
    "/overview",
    "Overview",
    "M3 3h7v7H3z M14 3h7v7h-7z M3 14h7v7H3z M14 14h7v7h-7z",
  ],
  ["/explore", "Explore", "M4 20V10h3v10z M11 20V4h3v16z M18 20v-7h3v7z"],
  ["/predictions", "Predictions", "M2 18l7-8 4 4 8-9 M14 5h7v7"],
  [
    "/model-data",
    "Model & Data",
    "M3 6a9 3 0 1 0 18 0a9 3 0 1 0-18 0v12a9 3 0 0 0 18 0V6 M3 12a9 3 0 0 0 18 0",
  ],
];

export function Icon({ path }: { path: string }) {
  return (
    <svg
      aria-hidden="true"
      width="20"
      height="20"
      viewBox="0 0 24 24"
      fill="none"
      stroke="currentColor"
      strokeWidth="1.8"
      strokeLinejoin="round"
      strokeLinecap="round"
    >
      <path d={path} />
    </svg>
  );
}

export function Layout() {
  const { user } = useSession();
  const [open, setOpen] = useState(false);
  const { pathname } = useLocation();
  const main = useRef<HTMLElement>(null);
  useEffect(() => {
    document.title =
      (pages.find(([url]) => url === pathname)?.[1] ??
        (pathname === "/account" ? "Account" : "Users")) + " · NYC311-ML";
    setOpen(false);
    main.current?.focus();
    window.scrollTo(0, 0);
  }, [pathname]);

  return (
    <>
      <aside>
        <header>
          <strong>
            <Icon path="M2 21h20 M4 21V9h5v12 M9 21V4h6v17 M15 21V12h5v9 M12 4V1" />{" "}
            NYC311-ML
          </strong>
          <button
            aria-controls="navigation"
            aria-expanded={open}
            onClick={() => setOpen(!open)}
          >
            {open ? "Close" : "Menu"}
          </button>
        </header>
        <nav id="navigation" aria-label="Main" className={open ? "open" : ""}>
          {pages.map(([url, title, icon]) => (
            <NavLink key={url} to={url} onClick={() => setOpen(false)}>
              <Icon path={icon} />
              {title}
            </NavLink>
          ))}
          <div className="profile">
            {user?.role === "Admin" && (
              <NavLink to="/admin/users" onClick={() => setOpen(false)}>
                Users
              </NavLink>
            )}
            <NavLink to="/account" onClick={() => setOpen(false)}>
              Account · {user?.name}
            </NavLink>
            <Logout />
          </div>
        </nav>
      </aside>
      <main ref={main} tabIndex={-1}>
        <Outlet />
        <footer>
          NYC311-ML · Portfolio project using NYC Open Data. Not affiliated with
          or endorsed by the City of New York.
        </footer>
      </main>
    </>
  );
}
