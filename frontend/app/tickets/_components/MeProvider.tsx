"use client";

import React, { createContext, useContext } from "react";
import type { User } from "@/lib/types";

const MeContext = createContext<User | null>(null);

export function MeProvider({ me, children }: { me: User; children: React.ReactNode }) {
  return <MeContext.Provider value={me}>{children}</MeContext.Provider>;
}

export function useMe() {
  const me = useContext(MeContext);
  if (!me) throw new Error("MeContext not set");
  return me;
}
