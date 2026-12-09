"use client";

import Link from "next/link";
import { usePathname } from "next/navigation";
import { Logo } from "./ui";

const LINKS = [
  { href: "/desk", label: "Queue" },
  { href: "/desk/approvals", label: "Approvals" },
  { href: "/desk/intake", label: "New case" },
  { href: "/desk/agent-payments", label: "Agent payments" },
  { href: "/desk/rules", label: "Rules" },
];

export default function DeskNav() {
  const path = usePathname();
  return (
    <header className="sticky top-0 z-10 border-b border-ink-2 bg-ink text-paper">
      <div className="mx-auto flex max-w-6xl flex-wrap items-center gap-x-6 gap-y-2 px-4 py-3">
        {/* a plain link: the home page is the static website, not a Next.js page */}
        <a href="/" aria-label="Fendr website">
          <Logo dark />
        </a>
        <nav className="flex flex-wrap gap-1 text-sm">
          {LINKS.map((l) => {
            const active = l.href === "/desk" ? path === "/desk" || path.startsWith("/desk/cases") : path.startsWith(l.href);
            return (
              <Link key={l.href} href={l.href}
                className={`rounded-md px-3 py-2 ${active ? "bg-paper text-ink" : "text-paper/80 hover:bg-ink-2 hover:text-paper"}`}>
                {l.label}
              </Link>
            );
          })}
        </nav>
        <span className="ml-auto hidden text-xs text-paper/60 md:inline">Demo date: 24 Nov 2026, 10:00 IST · synthetic data</span>
      </div>
    </header>
  );
}

export function DeskNavFallback() {
  return (
    <header className="sticky top-0 z-10 border-b border-ink-2 bg-ink text-paper">
      <div className="mx-auto flex max-w-6xl items-center px-4 py-3">
        <Logo dark />
      </div>
    </header>
  );
}
