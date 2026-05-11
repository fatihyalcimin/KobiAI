import { AlertTriangle, ClipboardList, PackageSearch, Truck } from "lucide-react";

const cardConfig = [
  {
    key: "today_orders",
    label: "Bugünkü siparişler",
    icon: ClipboardList,
    tone: "text-kobipurple bg-[#F0EDFF]",
  },
  {
    key: "delayed_shipments",
    label: "Gecikme riski olan kargolar",
    icon: Truck,
    tone: "text-amber-700 bg-amber-50",
  },
  {
    key: "critical_inventory",
    label: "Kritik stok ürünleri",
    icon: AlertTriangle,
    tone: "text-rose-700 bg-rose-50",
  },
  {
    key: "procurement_count",
    label: "Tedarik önerileri",
    icon: PackageSearch,
    tone: "text-emerald-700 bg-emerald-50",
  },
];

export default function DashboardCards({ summary }) {
  const values = {
    today_orders: summary?.today_orders ?? 0,
    delayed_shipments: summary?.delayed_shipments ?? 0,
    critical_inventory: summary?.critical_inventory ?? 0,
    procurement_count: summary?.procurement_recommendations?.length ?? 0,
  };

  return (
    <div className="grid gap-4 sm:grid-cols-2 xl:grid-cols-4">
      {cardConfig.map((card) => {
        const Icon = card.icon;
        return (
          <article key={card.key} className="rounded-lg border border-kobiborder bg-white p-5 shadow-sm">
            <div className="flex items-center justify-between gap-4">
              <div>
                <p className="text-sm font-medium text-slate-500">{card.label}</p>
                <p className="mt-3 text-3xl font-bold text-kobinavy">{values[card.key]}</p>
              </div>
              <div className={`grid h-11 w-11 place-items-center rounded-lg ${card.tone}`}>
                <Icon size={22} />
              </div>
            </div>
          </article>
        );
      })}
    </div>
  );
}
