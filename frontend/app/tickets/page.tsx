"use client";

import { useEffect, useState } from "react";
import { apiFetch } from "@/lib/api";
import type { Ticket } from "@/lib/types";
import Link from "next/link";
import { useMe } from "./_components/MeProvider";

export default function TicketsPage() {
  const me = useMe();

  const [tickets, setTickets] = useState<Ticket[]>([]);
  const [title, setTitle] = useState("");
  const [description, setDescription] = useState("");
  const [error, setError] = useState<string | null>(null);

  // admin assign per-ticket
  const [agentIdByTicket, setAgentIdByTicket] = useState<Record<number, string>>({});

  async function load() {
    const data = (await apiFetch("/tickets/")) as Ticket[];
    setTickets(data);
  }

  useEffect(() => {
    load().catch((e) => setError(String(e.message ?? e)));
  }, []);

  async function createTicket(e: React.FormEvent) {
    e.preventDefault();
    setError(null);
    try {
      await apiFetch("/tickets/", {
        method: "POST",
        body: JSON.stringify({ title, description }),
      });
      setTitle("");
      setDescription("");
      await load();
    } catch (e: any) {
      setError(e.message);
    }
  }

  async function assign(ticketId: number) {
    setError(null);
    try {
      const agent_id = Number(agentIdByTicket[ticketId]);
      await apiFetch(`/tickets/${ticketId}/assign`, {
        method: "POST",
        body: JSON.stringify({ agent_id }),
      });
      await load();
    } catch (e: any) {
      setError(e.message);
    }
  }

  return (
    <div>
      <h1>Tickets</h1>

      <form
        onSubmit={createTicket}
        style={{ margin: "16px 0", padding: 12, border: "1px solid #ddd", borderRadius: 10 }}
      >
        <h3>Crear ticket</h3>
        <input
          placeholder="Título"
          value={title}
          onChange={(e) => setTitle(e.target.value)}
          style={{ width: "100%", padding: 10, margin: "6px 0" }}
        />
        <textarea
          placeholder="Descripción"
          value={description}
          onChange={(e) => setDescription(e.target.value)}
          style={{ width: "100%", padding: 10, margin: "6px 0", minHeight: 90 }}
        />
        <button style={{ padding: 10 }}>Crear</button>
      </form>

      {error && <pre style={{ color: "crimson", whiteSpace: "pre-wrap" }}>{error}</pre>}

      <div style={{ marginTop: 18 }}>
        {tickets.map((t) => (
          <div key={t.id} style={{ padding: 12, border: "1px solid #eee", borderRadius: 10, marginBottom: 10 }}>
            <div style={{ display: "flex", justifyContent: "space-between", gap: 12 }}>
              <strong>
                #{t.id} — {t.title}
              </strong>
              <span>{t.status}</span>
            </div>

            <div style={{ marginTop: 6, color: "#444" }}>{t.description}</div>

            <div style={{ marginTop: 8, fontSize: 13, color: "#666" }}>
              created_by: {t.created_by} · assigned_to: {t.assigned_to ?? "-"}
            </div>

            <div style={{ marginTop: 8, display: "flex", justifyContent: "space-between", alignItems: "center" }}>
              <Link href={`/tickets/${t.id}`}>Ver detalle</Link>

              {me.role === "ADMIN" && (
                <div style={{ display: "flex", gap: 8, alignItems: "center" }}>
                  <input
                    placeholder="agent_id"
                    value={agentIdByTicket[t.id] ?? ""}
                    onChange={(e) => setAgentIdByTicket((prev) => ({ ...prev, [t.id]: e.target.value }))}
                    style={{ width: 120, padding: 8 }}
                  />
                  <button type="button" onClick={() => assign(t.id)} style={{ padding: "8px 10px" }}>
                    Asignar
                  </button>
                </div>
              )}
            </div>
          </div>
        ))}
      </div>
    </div>
  );
}
