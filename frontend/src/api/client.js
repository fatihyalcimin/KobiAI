const API_BASE_URL = import.meta.env.VITE_API_BASE_URL || "http://127.0.0.1:8000";

async function request(path, options = {}) {
  const response = await fetch(`${API_BASE_URL}${path}`, {
    headers: {
      "Content-Type": "application/json",
      ...(options.headers || {}),
    },
    ...options,
  });

  const data = await response.json().catch(() => ({}));

  if (!response.ok) {
    throw new Error(data.detail || "API isteği tamamlanamadı");
  }

  return data;
}

export function sendChatMessage(message) {
  return request("/chat", {
    method: "POST",
    body: JSON.stringify({ message }),
  });
}

export function getDashboardSummary() {
  return request("/dashboard/summary");
}

export function getOrders() {
  return request("/orders");
}

export function getInventory() {
  return request("/inventory");
}

export function getShipments() {
  return request("/shipments");
}

export function getSuppliers() {
  return request("/suppliers");
}
