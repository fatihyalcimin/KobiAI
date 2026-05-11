import { useEffect, useState } from "react";

import { getInventory } from "../api/client.js";
import DataState from "../components/DataState.jsx";
import PageShell from "../components/PageShell.jsx";

export default function InventoryPage() {
  const [items, setItems] = useState([]);
  const [error, setError] = useState("");
  const [isLoading, setIsLoading] = useState(true);

  useEffect(() => {
    getInventory()
      .then((data) => setItems(data.items || []))
      .catch((requestError) => setError(requestError.message || "Stok verisi alınamadı"))
      .finally(() => setIsLoading(false));
  }, []);

  return (
    <PageShell title="Stok Yönetimi" subtitle="Kritik eşik, mevcut stok ve yeniden sipariş miktarları">
      <DataState isLoading={isLoading} error={error}>
        <div className="grid gap-4 md:grid-cols-2 xl:grid-cols-3">
          {items.map((item) => (
            <article key={item.inventory_id} className="rounded-lg border border-kobiborder bg-white p-5 shadow-sm">
              <div className="flex items-start justify-between gap-3">
                <div>
                  <h3 className="text-base font-bold text-kobinavy">{item.product.name}</h3>
                  <p className="mt-1 text-sm text-slate-500">{item.product.category}</p>
                </div>
                <span
                  className={`rounded-full px-2.5 py-1 text-xs font-bold ${
                    item.is_critical ? "bg-rose-50 text-rose-700" : "bg-emerald-50 text-emerald-700"
                  }`}
                >
                  {item.is_critical ? "Kritik" : "Yeterli"}
                </span>
              </div>
              <div className="mt-5 grid grid-cols-3 gap-3 text-sm">
                <div>
                  <p className="text-slate-500">Stok</p>
                  <p className="mt-1 font-bold">{item.stock_quantity}</p>
                </div>
                <div>
                  <p className="text-slate-500">Eşik</p>
                  <p className="mt-1 font-bold">{item.critical_threshold}</p>
                </div>
                <div>
                  <p className="text-slate-500">Öneri</p>
                  <p className="mt-1 font-bold">{item.reorder_quantity}</p>
                </div>
              </div>
              <p className="mt-4 text-xs font-medium text-slate-500">Depo: {item.warehouse_location}</p>
            </article>
          ))}
        </div>
      </DataState>
    </PageShell>
  );
}
