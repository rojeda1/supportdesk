"use client";

import { apiFetch } from "@/lib/api";
import type { Comment, Ticket } from "@/lib/types";
import { useEffect, useState } from "react";
import { useParams } from "next/navigation";
import Link from "next/link";
import { useMe } from "../_components/MeProvider";

const statuses: Ticket["status"][] = ["OPEN", "IN_PROGRESS", "CLOSED"];

export default function TicketDetailPage() {
  const me = useMe();
  const params = useParams<{ id: string }>();
  const id = Number(params.id);

  const [ticket, setTicket] = useState<Ticket | null>(null);
  const [comments, setComments] = useState<Comment[]>([]);
  const [body, setBody] = useState("");
  const [isInternal, setIsInternal] = useState(false);
  const [newStatus, setNewStatus] = useState<Ticket["status"]>("OPEN");
  const [error, setError] = useState<string | null>(null);

  async function load() {
    const t = (await apiFetch(`/tickets/${id}`)) as Ticket;
    const c = (await apiFetch(`/tickets/${id}/comments`)) as Comment[];
    setTicket(t);
    setNewStatus(t.status);
    setComments(c);
  }

  useEffect(() => {
    load().catch((e) => setError(String(e.message ?? e)));
  }, [id]);

  async function addComment(e: React.FormEvent) {
    e.preventDefault();
    setError(null);
    try {
      await apiFetch(`/tickets/${id}/comments`, {
        method: "POST",
        body: JSON.stringify({ body, is_internal: me.role !== "CLIENTE" ? isInternal : false }),
      });
      setBody("");
      setIsInternal(false);
      await load();
    } catch (e: any) {
      setError(e.message);
    }
  }

  async function changeStatus() {
    setError(null);
    try {
      await apiFetch(`/tickets/${id}/status`, {
        method: "POST",
        body: JSON.stringify({ status: newStatus }),
      });
      await load();
    } catch (e: any) {
      setError(e.message);
    }
  }

  if (!ticket) return <div style={{ padding: 10 }}>Cargando...</div>;

  return (
    <div>
      <Link href="/tickets">← Volver</Link>

      <h1 style={{ marginTop: 10 }}>Ticket #{ticket.id}</h1>

      <div style={{ padding: 12, border: "1px solid #eee", borderRadius: 10 }}>
        <div style={{ display: "flex", justifyContent: "space-between" }}>
          <strong>{ticket.title}</strong>
          <span>{ticket.status}</span>
        </div>
        <div style={{ marginTop: 8 }}>{ticket.description}</div>
        <div style={{ marginTop: 8, fontSize: 13, color: "#666" }}>
          created_by: {ticket.created_by} · assigned_to: {ticket.assigned_to ?? "-"}
        </div>

        <div style={{ marginTop: 12, display: "flex", gap: 8, alignItems: "center" }}>
          <select value={newStatus} onChange={(e) => setNewStatus(e.target.value as Ticket["status"])} style={{ padding: 8 }}>
            {statuses.map((s) => (
              <option key={s} value={s}>
                {s}
              </option>
            ))}
          </select>
          <button type="button" onClick={changeStatus} style={{ padding: "8px 10px" }}>
            Cambiar estado
          </button>
        </div>
      </div>

      <h3 style={{ marginTop: 18 }}>Comentarios</h3>
      {comments.map((c) => (
        <div key={c.id} style={{ padding: 10, border: "1px solid #f0f0f0", borderRadius: 10, marginBottom: 8 }}>
          <div style={{ fontSize: 12, color: "#666" }}>
            #{c.id} — author {c.author_id} {c.is_internal ? "(interno)" : ""}
          </div>
          <div style={{ marginTop: 6, whiteSpace: "pre-wrap" }}>{c.body}</div>
        </div>
      ))}

      <form onSubmit={addComment} style={{ marginTop: 12, padding: 12, border: "1px solid #ddd", borderRadius: 10 }}>
        <textarea
          value={body}
          onChange={(e) => setBody(e.target.value)}
          placeholder="Escribí un comentario..."
          style={{ width: "100%", padding: 10, minHeight: 80 }}
        />

        {me.role !== "CLIENTE" && (
          <label style={{ display: "flex", alignItems: "center", gap: 8, marginTop: 8, fontSize: 13 }}>
            <input type="checkbox" checked={isInternal} onChange={(e) => setIsInternal(e.target.checked)} />
            Comentario interno (solo AGENTE/ADMIN lo ven)
          </label>
        )}

        <button style={{ padding: 10, marginTop: 8 }}>Comentar</button>
      </form>

      {error && <pre style={{ marginTop: 12, color: "crimson", whiteSpace: "pre-wrap" }}>{error}</pre>}
    </div>
  );
}
