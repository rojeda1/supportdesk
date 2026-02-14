import { redirect } from "next/navigation";
import { serverApiFetch } from "@/lib/serverApi";

export default async function LogoutPage() {
  await serverApiFetch("/auth/logout", { method: "POST" });
  redirect("/login");
}
