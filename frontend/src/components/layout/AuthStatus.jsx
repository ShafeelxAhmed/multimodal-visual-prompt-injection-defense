import { useEffect, useState } from "react";
import { LogIn, User } from "lucide-react";

import { DockItem, DockLabel, DockIcon } from "../ui/Dock";
import { GOOGLE_LOGIN_URL, GOOGLE_LOGOUT_URL, getMe } from "../../services/authService";

function AuthDockItem({ children, className = "" }) {
  return (
    <DockItem className={`aspect-square rounded-full border border-border/60 bg-surface-solid transition-colors hover:border-primary/40 ${className}`}>
      {children}
    </DockItem>
  );
}

export default function AuthStatus() {
  const [user, setUser] = useState(null);
  const [loaded, setLoaded] = useState(false);

  useEffect(() => {
    let active = true;

    getMe()
      .then((data) => active && setUser(data))
      .catch(() => active && setUser(null))
      .finally(() => active && setLoaded(true));

    return () => {
      active = false;
    };
  }, []);

  if (!loaded) {
    return null;
  }

  if (!user) {
    return (
      <AuthDockItem>
        <DockLabel>Sign in</DockLabel>
        <DockIcon>
          <a
            href={GOOGLE_LOGIN_URL}
            className="flex h-full w-full items-center justify-center rounded-full"
            title="Sign in with Google"
          >
            <LogIn className="h-[70%] w-[70%] text-content" />
          </a>
        </DockIcon>
      </AuthDockItem>
    );
  }

  return (
    <AuthDockItem>
      <DockLabel>{user.name ?? user.email}</DockLabel>
      <DockIcon>
        <a
          href={GOOGLE_LOGOUT_URL}
          className="flex h-full w-full items-center justify-center rounded-full"
          title={`Signed in as ${user.email} — click to sign out`}
        >
          {user.picture ? (
            <img
              src={user.picture}
              alt=""
              className="h-[80%] w-[80%] rounded-full object-cover"
              referrerPolicy="no-referrer"
            />
          ) : (
            <User className="h-[70%] w-[70%] text-content" />
          )}
        </a>
      </DockIcon>
    </AuthDockItem>
  );
}
