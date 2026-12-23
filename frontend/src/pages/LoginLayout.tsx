import type { ReactNode } from "react";
import { Icon } from "../Layout";
import "./login.css";

const features = [
  [
    "Explore complaints",
    "Understand patterns across boroughs and complaint types.",
    "M17 10a7 7 0 1 1-14 0 7 7 0 0 1 14 0m-2 5 6 6",
  ],
  [
    "Compare agencies",
    "Examine service activity and closure outcomes.",
    "M4 20V9h3v11z M11 20V3h3v17z M18 20v-7h3v7z",
  ],
  [
    "Predict outcomes",
    "Estimate closure categories using machine learning.",
    "M2 18l7-8 4 4 8-9 M14 5h7v7",
  ],
];

export function LoginLayout({ children }: { children: ReactNode }) {
  return (
    <main className="login">
      <div className="login-intro">
        <div className="login-copy">
          <div className="login-brand">
            <svg
              aria-hidden="true"
              width="36"
              height="36"
              viewBox="0 0 36 36"
              fill="currentColor"
            >
              <path d="M1 32V17l8-4v19zm12 0V7l9-5v30zm13 0V14l8-4v22z" />
            </svg>
            NYC 311 Analytics
          </div>
          <h1>
            Understand how
            <br /> <span>New York</span> responds.
          </h1>
          <p>
            Explore service requests, compare agencies and boroughs, and
            estimate complaint closure times.
          </p>
          <ul>
            {features.map(([title, description, path]) => (
              <li key={title}>
                <Icon path={path} />
                <div>
                  <strong>{title}</strong>
                  {description}
                </div>
              </li>
            ))}
          </ul>
        </div>
      </div>
      <div className="login-panel">
        {children}
        <small>
          Portfolio project · Not affiliated with the City of New York.
        </small>
      </div>
    </main>
  );
}
