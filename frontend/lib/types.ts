export type User = { id: number; email: string; role: string };

export type Ticket = {
  id: number;
  title: string;
  description: string;
  status: "OPEN" | "IN_PROGRESS" | "CLOSED";
  created_by: number;
  assigned_to: number | null;
};

export type Comment = {
  id: number;
  ticket_id: number;
  author_id: number;
  body: string;
  is_internal: boolean;
};
