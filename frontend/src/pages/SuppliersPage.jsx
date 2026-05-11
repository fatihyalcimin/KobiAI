import { useEffect, useState } from "react";

import { getSuppliers } from "../api/client.js";
import DataState from "../components/DataState.jsx";
import PageShell from "../components/PageShell.jsx";

export default function SuppliersPage() {
  const [suppliers, setSuppliers] = useState([]);
  const [error, setError] = useState("");
  const [isLoading, setIsLoading] = useState(true);

  useEffect(() => {
    getSuppliers()
      .then((data) => setSuppliers(data.items || []))
      .catch((requestError) => setError(requestError.message || "Tedarikçi verisi alınamadı"))
      .finally(() => setIsLoading(false));
  }, []);

  return (
    <PageShell title="Tedarikçiler" subtitle="Ürün grupları, iletişim ve tedarik süreleri">
      <DataState isLoading={isLoading} error={error}>
        <div className="grid gap-4 lg:grid-cols-2">
          {suppliers.map((supplier) => (
            <article key={supplier.supplier_id} className="rounded-lg border border-kobiborder bg-white p-5 shadow-sm">
              <div className="flex items-start justify-between gap-4">
                <div>
                  <h3 className="text-base font-bold text-kobinavy">{supplier.name}</h3>
                  <p className="mt-1 text-sm font-medium text-slate-500">{supplier.product_group}</p>
                </div>
                <span className="rounded-full bg-[#F0EDFF] px-2.5 py-1 text-xs font-bold text-kobipurple">
                  {supplier.city}
                </span>
              </div>
              <div className="mt-5 grid gap-3 text-sm sm:grid-cols-2">
                <p>
                  <span className="font-semibold">Yetkili:</span> {supplier.contact_person}
                </p>
                <p>
                  <span className="font-semibold">E-posta:</span> {supplier.contact_email}
                </p>
                <p>
                  <span className="font-semibold">Termin:</span> {supplier.average_lead_time_days} gün
                </p>
                <p>
                  <span className="font-semibold">Min. sipariş:</span> {supplier.minimum_order_quantity}
                </p>
              </div>
              <div className="mt-5 flex gap-2 text-xs font-bold">
                <span className="rounded-full bg-slate-50 px-2.5 py-1 text-slate-600">
                  {supplier.product_count} ürün
                </span>
                <span className="rounded-full bg-amber-50 px-2.5 py-1 text-amber-700">
                  {supplier.recommendation_count} tedarik önerisi
                </span>
              </div>
            </article>
          ))}
        </div>
      </DataState>
    </PageShell>
  );
}
