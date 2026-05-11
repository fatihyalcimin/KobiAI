import { useEffect, useState } from "react";

import { getOrders } from "../api/client.js";
import DataState from "../components/DataState.jsx";
import PageShell from "../components/PageShell.jsx";

export default function OrdersPage() {
  const [orders, setOrders] = useState([]);
  const [error, setError] = useState("");
  const [isLoading, setIsLoading] = useState(true);

  useEffect(() => {
    getOrders()
      .then((data) => setOrders(data.items || []))
      .catch((requestError) => setError(requestError.message || "Siparişler alınamadı"))
      .finally(() => setIsLoading(false));
  }, []);

  return (
    <PageShell title="Siparişler" subtitle="Müşteri, ürün ve kargo durumuyla son siparişler">
      <DataState isLoading={isLoading} error={error}>
        <div className="overflow-hidden rounded-lg border border-kobiborder bg-white shadow-sm">
          <table className="w-full text-left text-sm">
            <thead className="bg-slate-50 text-xs font-bold uppercase text-slate-500">
              <tr>
                <th className="px-4 py-3">Sipariş</th>
                <th className="px-4 py-3">Müşteri</th>
                <th className="px-4 py-3">Ürün</th>
                <th className="px-4 py-3">Durum</th>
                <th className="px-4 py-3">Kargo</th>
                <th className="px-4 py-3 text-right">Tutar</th>
              </tr>
            </thead>
            <tbody className="divide-y divide-slate-100">
              {orders.map((order) => (
                <tr key={order.order_id}>
                  <td className="px-4 py-3 font-bold text-kobipurple">#{order.order_id}</td>
                  <td className="px-4 py-3 text-[#172033]">{order.customer.full_name}</td>
                  <td className="px-4 py-3 text-[#172033]">{order.product.name}</td>
                  <td className="px-4 py-3">{order.order_status}</td>
                  <td className="px-4 py-3">
                    {order.shipment ? `${order.shipment.cargo_company} - ${order.shipment.shipment_status}` : "-"}
                  </td>
                  <td className="px-4 py-3 text-right font-semibold">
                    {order.total_amount_try.toLocaleString("tr-TR")} TL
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
