import { HousePlug } from "lucide-react";

export default function AuthLayout({ children }: { children: React.ReactNode }) {
  return (
    <div className="flex min-h-dvh w-full items-center justify-center bg-background px-4">
      <div className="w-full max-w-sm">
        <div className="mb-8 flex flex-col items-center gap-3">
          <div className="flex size-11 items-center justify-center rounded-xl bg-gradient-to-br from-violet-500 to-indigo-600 text-white shadow-lg shadow-indigo-500/20">
            <HousePlug className="size-6" />
          </div>
          <span className="text-lg font-semibold tracking-tight">
            HomeOps <span className="text-violet-400">AI</span>
          </span>
        </div>
        {children}
      </div>
    </div>
  );
}
