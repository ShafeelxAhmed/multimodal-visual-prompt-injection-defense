import { Link } from "react-router-dom";
import { FiGithub, FiLinkedin } from "react-icons/fi";

import { APP_NAME, NAV_LINKS } from "../../config/constants";

const resources = [
  { label: "Security Report", to: "/playground" },
  { label: "Dashboard", to: "/dashboard" },
  { label: "Documentation", to: "/about" },
];

const socials = [
  { label: "GitHub", icon: FiGithub },
  { label: "LinkedIn", icon: FiLinkedin },
];

export default function Footer() {
  return (
    <footer id="site-footer" className="border-t border-border bg-surface">
      <div className="mx-auto w-full max-w-7xl px-6 pb-32 pt-16">
        <div className="flex flex-col gap-12 lg:flex-row lg:items-start lg:justify-between">
          <div className="max-w-sm">
            <Link to="/" className="flex items-center gap-2.5">
              <span className="flex h-6 w-6 items-center justify-center rounded bg-primary/10 text-sm font-bold text-primary">
                D
              </span>
              <span className="text-lg font-bold tracking-tight text-content">
                {APP_NAME}
              </span>
            </Link>

            <p className="mt-3 text-sm leading-relaxed text-muted">
              Multimodal visual prompt injection defense for enterprise AI
              systems — protecting against malicious instructions hidden in
              text, images, documents, and encoded content.
            </p>

            <p className="mt-6 text-sm text-faint">
              © {new Date().getFullYear()} {APP_NAME}. All rights reserved.
            </p>
          </div>

          <div className="grid grid-cols-2 gap-10 sm:grid-cols-3">
            <div>
              <h3 className="text-sm font-semibold text-content">Pages</h3>
              <ul className="mt-4 space-y-2.5">
                {NAV_LINKS.map((link) => (
                  <li key={link.to}>
                    <Link
                      to={link.to}
                      className="text-sm text-muted transition-colors hover:text-content"
                    >
                      {link.label}
                    </Link>
                  </li>
                ))}
              </ul>
            </div>

            <div>
              <h3 className="text-sm font-semibold text-content">Resources</h3>
              <ul className="mt-4 space-y-2.5">
                {resources.map((link) => (
                  <li key={link.label}>
                    <Link
                      to={link.to}
                      className="text-sm text-muted transition-colors hover:text-content"
                    >
                      {link.label}
                    </Link>
                  </li>
                ))}
              </ul>
            </div>

            <div>
              <h3 className="text-sm font-semibold text-content">Socials</h3>
              <ul className="mt-4 space-y-2.5">
                {socials.map((s) => (
                  <li key={s.label}>
                    <a
                      href="#"
                      onClick={(e) => e.preventDefault()}
                      className="inline-flex items-center gap-2 text-sm text-muted transition-colors hover:text-content"
                    >
                      <s.icon className="h-4 w-4" />
                      {s.label}
                    </a>
                  </li>
                ))}
              </ul>
            </div>
          </div>
        </div>

        <div className="mt-16 w-full">
          <p className="bg-gradient-to-b from-muted to-content bg-clip-text text-center text-3xl font-bold leading-none tracking-tighter text-transparent select-none md:text-5xl lg:text-[10rem]">
            {APP_NAME}
          </p>
        </div>
      </div>
    </footer>
  );
}