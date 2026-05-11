import {
  BarChart3,
  Boxes,
  Home,
  PackageCheck,
  Settings,
  ShoppingCart,
  Truck,
  UsersRound,
} from "lucide-react";

const menuItems = [
  { label: "Anasayfa", icon: Home, page: "chat" },
  { label: "Operasyon Paneli", icon: BarChart3, page: "dashboard" },
  { label: "Siparişler", icon: ShoppingCart, page: "orders" },
  { label: "Stok Yönetimi", icon: Boxes, page: "inventory" },
  { label: "Kargo Takibi", icon: Truck, page: "shipments" },
  { label: "Tedarikçiler", icon: UsersRound, page: "suppliers" },
  { label: "Ayarlar", icon: Settings },
];

export default function Sidebar({ activePage, onNavigate }) {
  return (
    <aside className="hidden w-[260px] shrink-0 border-r border-kobiborder bg-white px-3 py-4 md:flex md:flex-col">
      <div className="mb-7 flex items-center gap-3 px-2">
        <div className="grid h-9 w-9 place-items-center rounded-lg bg-kobipurple text-white">
          <PackageCheck size={20} />
        </div>
        <div>
          <p className="text-sm font-bold tracking-normal">KobiPilot</p>
          <p className="text-xs font-medium text-slate-500">Operasyon Asistanı</p>
        </div>
      </div>

      <nav className="space-y-1">
        {menuItems.map((item) => {
          const Icon = item.icon;
          const isActive = item.page === activePage;
          return (
            <button
              key={item.label}
              type="button"
              onClick={() => item.page && onNavigate(item.page)}
              className={[
                "flex h-10 w-full items-center gap-3 rounded-lg px-3 text-left text-sm font-medium transition",
                isActive
                  ? "bg-[#EFEDFF] text-kobipurple"
                  : "text-[#18203D] hover:bg-slate-50",
              ].join(" ")}
            >
              <Icon size={18} />
              <span>{item.label}</span>
            </button>
          );
        })}
      </nav>
    </aside>
  );
}
