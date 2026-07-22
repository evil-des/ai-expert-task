const telegram = window.Telegram?.WebApp;
telegram?.ready();
telegram?.expand();

const labels = { unique_users: "Уникальных пользователей", starts: "Запусков /start", phones: "Передали телефон" };
const deliveryLabels = { pending: "Ожидают", processing: "Отправляются", sent: "Отправлены", failed: "Ошибки" };

function cards(target, values, captions) {
  document.querySelector(target).innerHTML = Object.entries(captions)
    .map(([key, caption]) => `<article><strong>${values[key] || 0}</strong><span>${caption}</span></article>`)
    .join("");
}

async function loadDashboard() {
  const response = await fetch("/api/v1/funnel/dashboard", {
    headers: { "X-Telegram-Init-Data": telegram?.initData || "" },
  });
  if (!response.ok) throw new Error(response.status === 403 ? "Нет доступа к дашборду." : "Не удалось проверить сессию Telegram.");
  const data = await response.json();
  cards("#cards", data.totals, labels);
  cards("#deliveries", data.deliveries, deliveryLabels);
  document.querySelector("#registrations").innerHTML = data.recent_registrations.map((item) => {
    const name = item.username ? `@${item.username}` : item.first_name || String(item.telegram_id);
    return `<tr><td>${name}</td><td>${item.phone}</td><td>${new Date(item.registered_at).toLocaleString("ru-RU")}</td></tr>`;
  }).join("") || "<tr><td colspan='3'>Регистраций пока нет</td></tr>";
}

loadDashboard().catch((error) => { document.querySelector("#error").textContent = error.message; });
