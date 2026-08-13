import { NavLink } from "react-router-dom";
import { Home, Info, Play, LayoutDashboard, Mail } from "lucide-react";

import { Dock, DockIcon, DockItem, DockLabel } from "../ui/Dock";
import AuthStatus from "./AuthStatus";

const items = [
  { label: "Home", to: "/", icon: Home, end: true },
  { label: "About", to: "/about", icon: Info },
  { label: "Playground", to: "/playground", icon: Play },
  { label: "Dashboard", to: "/dashboard", icon: LayoutDashboard },
];

function contactButtonClass() {
  return "flex h-full w-full items-center justify-center rounded-full";
}

export default function DockNavbar() {
  function handleContact() {
    document
      .getElementById("site-footer")
      ?.scrollIntoView({ behavior: "smooth" });
  }

  return (
    <div className="fixed bottom-4 left-1/2 z-50 -translate-x-1/2">
      <Dock>
        {items.map((item) => (
          <DockItem
            key={item.to}
            className="aspect-square rounded-full border border-border/60 bg-surface-solid transition-colors hover:border-primary/40"
          >
            <DockLabel>{item.label}</DockLabel>
            <DockIcon>
              <NavLink
                to={item.to}
                end={item.end}
                className="flex h-full w-full items-center justify-center rounded-full"
              >
                {({ isActive }) => (
                  <item.icon
                    className={`h-[70%] w-[70%] ${
                      isActive ? "text-primary" : "text-content"
                    }`}
                  />
                )}
              </NavLink>
            </DockIcon>
          </DockItem>
        ))}

        <DockItem
          onClick={handleContact}
          className="aspect-square rounded-full border border-border/60 bg-surface-solid transition-colors hover:border-primary/40"
        >
          <DockLabel>Contact</DockLabel>
          <DockIcon>
            <span className={contactButtonClass()}>
              <Mail className="h-[70%] w-[70%] text-content" />
            </span>
          </DockIcon>
        </DockItem>

        <AuthStatus />
      </Dock>
    </div>
  );
}