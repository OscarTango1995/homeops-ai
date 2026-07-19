"use client";

import * as React from "react";
import { useRouter } from "next/navigation";
import { AppShell } from "@/components/layout/app-shell";
import { useAuth } from "@/lib/auth/auth-context";

export default function AppGroupLayout({ children }: { children: React.ReactNode }) {
  const { status } = useAuth();
  const router = useRouter();

  React.useEffect(() => {
    if (status === "unauthenticated") {
      router.replace("/login");
    }
  }, [status, router]);

  if (status !== "authenticated") {
    return (
      <div className="flex h-dvh w-full items-center justify-center bg-background">
        <div className="size-8 animate-spin rounded-full border-2 border-muted border-t-violet-500" />
      </div>
    );
  }

  return <AppShell>{children}</AppShell>;
}
