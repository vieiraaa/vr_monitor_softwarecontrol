"use client";

import { useRouter } from "next/navigation";
import { ReactNode, useEffect } from "react";
import { Sidebar } from "@/components/layout/Sidebar";
import { Topbar } from "@/components/layout/Topbar";
import { useAuth } from "@/lib/auth-context";

export default function DashboardLayout({ children }: { children: ReactNode }) {
  const { user, loading } = useAuth();
  const router = useRouter();

  useEffect(() => {
    if (!loading && !user) {
      router.push("/login");
    }
  }, [loading, user, router]);

  if (loading || !user) {
    return (
      <div className="flex min-h-screen items-center justify-center text-sm text-text-secondary">
        Carregando...
      </div>
    );
  }

  return (
    <div className="flex min-h-screen gap-4 p-4">
      <Sidebar />
      <div className="flex flex-1 flex-col gap-4">
        <Topbar />
        <main className="flex-1">{children}</main>
      </div>
    </div>
  );
}
