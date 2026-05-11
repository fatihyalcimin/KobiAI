import { useMemo, useState } from "react";

import Header from "./components/Header.jsx";
import Sidebar from "./components/Sidebar.jsx";
import ChatPage from "./pages/ChatPage.jsx";
import DashboardPage from "./pages/DashboardPage.jsx";
import InventoryPage from "./pages/InventoryPage.jsx";
import OrdersPage from "./pages/OrdersPage.jsx";
import ShipmentsPage from "./pages/ShipmentsPage.jsx";
import SuppliersPage from "./pages/SuppliersPage.jsx";

const pageTitles = {
  chat: "Anasayfa",
  dashboard: "Operasyon Paneli",
  orders: "Siparişler",
  inventory: "Stok Yönetimi",
  shipments: "Kargo Takibi",
  suppliers: "Tedarikçiler",
};

export default function App() {
  const [activePage, setActivePage] = useState("chat");

  const pageTitle = useMemo(() => pageTitles[activePage] || "Anasayfa", [activePage]);

  function renderPage() {
    if (activePage === "dashboard") return <DashboardPage />;
    if (activePage === "orders") return <OrdersPage />;
    if (activePage === "inventory") return <InventoryPage />;
    if (activePage === "shipments") return <ShipmentsPage />;
    if (activePage === "suppliers") return <SuppliersPage />;
    return <ChatPage />;
  }

  return (
    <div className="min-h-screen bg-white text-kobinavy">
      <Header title={pageTitle} />
      <div className="flex min-h-[calc(100vh-64px)]">
        <Sidebar activePage={activePage} onNavigate={setActivePage} />
        <main className="relative flex min-w-0 flex-1 overflow-hidden rounded-tl-xl bg-gradient-to-b from-[#F0EEFF] via-[#FAFBFF] to-white">
          {renderPage()}
        </main>
      </div>
    </div>
  );
}
