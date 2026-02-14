"use client";

import Link from "next/link";
import { useMe } from "./MeProvider";

export default function UserBar() {
  const me = useMe();
  return (
    <div style={{ display: "flex", justifyContent: "space-between", marginBottom: 16 }}>
      <div>
        <strong>{me.email}</strong> <span style={{ color: "#666" }}>({me.role})</span>
      </div>
      <div style={{ display: "flex", gap: 12 }}>
        <Link href="/tickets">Tickets</Link>
        <Link href="/logout">Logout</Link>
      </div>
    </div>
  );
}
