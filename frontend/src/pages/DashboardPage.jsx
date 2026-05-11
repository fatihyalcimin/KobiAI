import { Loader2, RefreshCw } from "lucide-react";
import { useEffect, useState } from "react";

import { getDashboardSummary } from "../api/client.js";
import DashboardCards from "../components/DashboardCards.jsx";

export default function DashboardPage() {
  const [summary, setSummary] = useState(null);
  const [error, setError] = useState("");
  const [isLoading, setIsLoading] = useState(true);

  async function loadSummary() {
    setIsLoading(true);
    setError("");
    try {
      setSummary(await getDashboardSummary());
    } catch (requestError) {
      setError(requestError.message || "Operasyon özeti alınamadı");
    } finally {
      setIsLoading(false);
    }
  }

  useEffect(() => {
    loadSummary();
  }, []);

  return (
    <section className="scrollbar-thin h-full w-full overflow-y-auto px-5 py-8">
      <div className="mx-auto w-full max-w-6xl">
        <div className="mb-6 flex flex-wrap items-center justify-between gap-3">
          <div>
            <h2 className="text-2xl font-bold text-kobinavy">Operasyon Paneli</h2>
            <p className="mt-1 text-sm font-medium text-slate-500">
              Sipariş, stok, kargo ve tedarik görünümü
            </p>
          </div>
          <button
            type="button"
            onClick={loadSummary}
            className="flex h-10 items-center gap-2 rounded-lg border border-kobiborder bg-white px-4 text-sm font-semibold text-[#172033] shadow-sm transition hover:border-kobipurple hover:text-kobipurple"
          >
            <RefreshCw size={16} />
            Yenile
          </button>
        </div>

        {isLoading ? (
          <div className="flex h-64 items-center justify-center rounded-lg border border-kobiborder bg-white text-slate-500">
            <Loader2 size={22} className="mr-2 animate-spin" />
            Yükleniyor
          </div>
        ) : error ? (
          <div className="rounded-lg border border-rose-200 bg-rose-50 px-4 py-3 text-sm font-medium text-rose-700">
            {error}
          </div>
        ) : (
          <div className="space-y-6">
            <DashboardCards summary={summary} />

            <div className="grid gap-6 xl:grid-cols-[1fr_1.15fr]">
              <section className="rounded-lg border border-kobiborder bg-white p-5 shadow-sm">
                <h3 className="text-base font-bold text-kobinavy">En çok sipariş edilen ürünler</h3>
                <div className="mt-4 space-y-3">
                  {summary.top_ordered_products.map((product, index) => (
                    <div
                      key={product.product_id}
                      className="flex items-center justify-between gap-3 border-b border-slate-100 pb-3 last:border-b-0 last:pb-0"
                    >
                      <div className="flex min-w-0 items-center gap-3">
                        <span className="grid h-8 w-8 shrink-0 place-items-center rounded-lg bg-[#F0EDFF] text-sm font-bold text-kobipurple">
                          {index + 1}
                        </span>
                        <div className="min-w-0">
                          <p className="truncate text-sm font-semibold text-[#172033]">{product.name}</p>
                          <p className="text-xs font-medium text-slate-500">{product.order_count} sipariş</p>
                        </div>
                      </div>
                      <p className="text-sm font-bold text-kobinavy">{product.ordered_quantity}</p>
                    </div>
                  ))}
                </div>
              </section>

              <section className="rounded-lg border border-kobiborder bg-white p-5 shadow-sm">
                <h3 className="text-base font-bold text-kobinavy">Tedarik önerisi olan ürünler</h3>
                <div className="mt-4 overflow-hidden rounded-lg border border-slate-100">
                  <table className="w-full table-fixed text-left text-sm">
                    <thead className="bg-slate-50 text-xs font-bold uppercase text-slate-500">
                      <tr>
                        <th className="px-4 py-3">Ürün</th>
                        <th className="w-24 px-4 py-3">Stok</th>
                        <th className="w-28 px-4 py-3">Öneri</th>
                        <th className="w-28 px-4 py-3">Öncelik</th>
                      </tr>
                    </thead>
                    <tbody className="divide-y divide-slate-100">
                      {summary.procurement_recommendations.slice(0, 6).map((item) => (
                        <tr key={item.recommendation_id}>
                          <td className="px-4 py-3 font-semibold text-[#172033]">{item.product.name}</td>
                          <td className="px-4 py-3 text-slate-600">{item.current_stock}</td>
                          <td className="px-4 py-3 text-slate-600">{item.recommended_quantity}</td>
                          <td className="px-4 py-3">
                            <span className="rounded-full bg-amber-50 px-2.5 py-1 text-xs font-bold text-amber-700">
                              {item.urgency}
                            </span>
                          </td>
                        </tr>
                      ))}
                    </tbody>
                  </table>
                </div>
              </section>
            </div>
          </div>
        )}
      </div>
    </section>
  );
}
