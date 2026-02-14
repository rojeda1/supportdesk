import { redirect } from "next/navigation";
import { serverApiFetch } from "@/lib/serverApi";
import UserBar from "./_components/UserBar";
import { MeProvider } from "./_components/MeProvider";
import type { User } from "@/lib/types";

export default async function TicketsLayout({ children }: { children: React.ReactNode }) {
  const res = await serverApiFetch("/auth/me");
  if (res.status === 401) redirect("/login");
  if (!res.ok) redirect("/login");

  const me = (await res.json()) as User;

  return (
    <div style={{ maxWidth: 860, margin: "30px auto", fontFamily: "Arial" }}>
      <MeProvider me={me}>
        <UserBar />
        {children}
      </MeProvider>
    </div>
  );
}
