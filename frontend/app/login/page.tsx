"use client";

import { useState } from "react";
import { apiFetch } from "@/lib/api";
import type { User } from "@/lib/types";
import { useRouter } from "next/navigation";

export default function LoginPage() {
  const router = useRouter();
  const [email, setEmail] = useState("ricardo@test.com");
  const [password, setPassword] = useState("Password123");
  const [error, setError] = useState<string | null>(null);

  async function onSubmit(e: React.FormEvent) {
    e.preventDefault();
    setError(null);
    try {
      const user = (await apiFetch("/auth/login", {
        method: "POST",
        body: JSON.stringify({ email, password }),
      })) as User;

      router.push("/tickets");
    } catch (err: any) {
      setError(err.message);
    }
  }

  return (
    <div style={{ maxWidth: 420, margin: "40px auto", fontFamily: "Arial" }}>
      <h1>Login</h1>
      <form onSubmit={onSubmit}>
        <label>Email</label>
        <input value={email} onChange={(e) => setEmail(e.target.value)} style={{ width: "100%", padding: 10, margin: "6px 0 12px" }} />
        <label>Password</label>
        <input type="password" value={password} onChange={(e) => setPassword(e.target.value)} style={{ width: "100%", padding: 10, margin: "6px 0 12px" }} />
        <button style={{ padding: 10, width: "100%" }}>Entrar</button>
      </form>
      {error && <pre style={{ marginTop: 12, color: "crimson", whiteSpace: "pre-wrap" }}>{error}</pre>}
      <p style={{ marginTop: 16, fontSize: 12, color: "#555" }}>
        Nota: se usa cookie httpOnly. No vas a ver el token en JS (y eso está bien).
      </p>
    </div>
  );
}
