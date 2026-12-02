"use client";

import Link from "next/link";
import { usePathname } from "next/navigation";

const nav = [
  { href: "/", label: "Dashboard", icon: "▦" },
  { href: "/resources", label: "Library", icon: "☰" },
  { href: "/resources/new", label: "Capture", icon: "＋" },
];

export default function Sidebar() {
  const pathname = usePathname();
  return (
    <aside className="hidden md:flex md:w-60 md:flex-col border-r border-neutral-200 dark:border-neutral-800 bg-neutral-50 dark:bg-neutral-950">
      <div className="px-5 py-6">
        <h1 className="text-xl font-bold tracking-tight">ArchiveAI</h1>
        <p className="text-xs text-neutral-500 mt-1">Personal knowledge archive</p>
      </div>
      <nav className="flex-1 px-3 space-y-1">
        {nav.map((item) => {
          const active = pathname === item.href;
          return (
            <Link
              key={item.href}
              href={item.href}
              className={`flex items-center gap-3 rounded-lg px-3 py-2 text-sm font-medium transition ${
                active
                  ? "bg-neutral-900 text-white dark:bg-neutral-100 dark:text-neutral-900"
                  : "text-neutral-700 hover:bg-neutral-200 dark:text-neutral-300 dark:hover:bg-neutral-800"
              }`}
            >
              <span className="text-base">{item.icon}</span>
              {item.label}
            </Link>
          );
        })}
      </nav>
      <div className="px-5 py-4 text-xs text-neutral-500 border-t border-neutral-200 dark:border-neutral-800">
        Obsidian · Linear inspired
      </div>
    </aside>
  );
}
