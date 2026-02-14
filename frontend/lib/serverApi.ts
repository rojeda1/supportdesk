import { cookies } from "next/headers";

const API_BASE =
  process.env.INTERNAL_API_BASE ?? "http://backend:8000";

export async function serverApiFetch(path: string, init: RequestInit = {}) {
  const cookieStore = await cookies();
  const cookieHeader = cookieStore.toString();

  const res = await fetch(`${API_BASE}${path}`, {
    ...init,
    headers: {
      ...(init.headers ?? {}),
      Cookie: cookieHeader,
      "Content-Type": "application/json",
    },
    cache: "no-store",
  });

  return res;
}
