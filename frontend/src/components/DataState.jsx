import { Loader2 } from "lucide-react";

export default function DataState({ isLoading, error, children }) {
  if (isLoading) {
    return (
      <div className="flex h-64 items-center justify-center rounded-lg border border-kobiborder bg-white text-slate-500">
        <Loader2 size={22} className="mr-2 animate-spin" />
        Yükleniyor
      </div>
    );
  }

  if (error) {
    return (
      <div className="rounded-lg border border-rose-200 bg-rose-50 px-4 py-3 text-sm font-medium text-rose-700">
        {error}
      </div>
    );
  }

  return children;
}
