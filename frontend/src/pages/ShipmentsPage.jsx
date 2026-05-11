import { useEffect, useState } from "react";

import { getShipments } from "../api/client.js";
import DataState from "../components/DataState.jsx";
import PageShell from "../components/PageShell.jsx";

export default function ShipmentsPage() {
  const [shipments, setShipments] = useState([]);
  const [error, setError] = useState("");
  const [isLoading, setIsLoading] = useState(true);

  useEffect(() => {
    getShipments()
      .then((data) => setShipments(data.items || []))
      .catch((requestError) => setError(requestError.message || "Kargo verisi alınamadı"))
      .finally(() => setIsLoading(false));
  }, []);

  return (
    <PageShell title="Kargo Takibi" subtitle="Gecikme riski ve teslimat durumları">
      <DataState isLoading={isLoading} error={error}>
        <div className="overflow-hidden rounded-lg border border-kobiborder bg-white shadow-sm">
          <table className="w-full text-left text-sm">
            <thead className="bg-slate-50 text-xs font-bold uppercase text-slate-500">
              <tr>
                <th className="px-4 py-3">Sipariş</th>
                <th className="px-4 py-3">Firma</th>
                <th className="px-4 py-3">Takip No</th>
                <th className="px-4 py-3">Durum</th>
                <th className="px-4 py-3">Teslim Şehri</th>
                <th className="px-4 py-3">Risk</th>
              </tr>
            </thead>
            <tbody className="divide-y divide-slate-100">
              {shipments.map((shipment) => (
                <tr key={shipment.shipment_id}>
                  <td className="px-4 py-3 font-bold text-kobipurple">#{shipment.order_id}</td>
                  <td className="px-4 py-3">{shipment.cargo_company}</td>
                  <td className="px-4 py-3">{shipment.tracking_no}</td>
                  <td className="px-4 py-3">{shipment.shipment_status}</td>
                  <td className="px-4 py-3">{shipment.delivery_city}</td>
                  <td className="px-4 py-3">
                    <span
                      className={`rounded-full px-2.5 py-1 text-xs font-bold ${
                        shipment.delay_risk ? "bg-rose-50 text-rose-700" : "bg-emerald-50 text-emerald-700"
                      }`}
                    >
                      {shipment.delay_risk ? "Risk var" : "Normal"}
                    </span>
                  </td>
                </tr>
              ))}
            </tbody>
          </table>
        </div>
      </DataState>
    </PageShell>
  );
}
