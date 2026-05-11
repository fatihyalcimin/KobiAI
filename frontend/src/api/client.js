const API_BASE_URL = import.meta.env.VITE_API_BASE_URL || "http://127.0.0.1:8000";
const API_TIMEOUT_MS = Number(import.meta.env.VITE_API_TIMEOUT_MS || 45000);

function apiErrorMessage(detail) {
  if (typeof detail === "string") {
    return detail;
  }
  if (detail && typeof detail.message === "string") {
    return detail.message;
  }
  return "API isteği tamamlanamadı";
}

async function request(path, options = {}) {
  const { timeoutMs = API_TIMEOUT_MS, ...fetchOptions } = options;
  const controller = new AbortController();
  const timeoutId = window.setTimeout(() => controller.abort(), timeoutMs);

  try {
    const response = await fetch(`${API_BASE_URL}${path}`, {
      headers: {
        "Content-Type": "application/json",
        ...(fetchOptions.headers || {}),
      },
      ...fetchOptions,
      signal: controller.signal,
    });

    const data = await response.json().catch(() => ({}));

    if (!response.ok) {
      throw new Error(apiErrorMessage(data.detail));
    }

    return data;
  } catch (error) {
    if (error.name === "AbortError") {
      throw new Error("API zaman aşımına uğradı. Backend çalışıyor mu kontrol edin.");
    }
    throw error;
  } finally {
    window.clearTimeout(timeoutId);
  }
}

export function sendChatMessage(message, history = []) {
  return request("/chat", {
    method: "POST",
    body: JSON.stringify({ message, history }),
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
