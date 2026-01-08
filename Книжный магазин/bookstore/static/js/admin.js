// JavaScript для административной панели

document.addEventListener("DOMContentLoaded", function () {
  // Инициализация админ-панели
  initAdminPanel();

  // Загрузка статистики
  loadAdminStats();

  // Инициализация графиков
  initCharts();
});

// Инициализация админ-панели
function initAdminPanel() {
  // Активация вкладок
  const tabs = document.querySelectorAll(".tab");
  tabs.forEach((tab) => {
    tab.addEventListener("click", () => {
      // Удаляем активный класс у всех вкладок
      tabs.forEach((t) => t.classList.remove("active"));
      // Добавляем активный класс текущей вкладке
      tab.classList.add("active");

      // Показываем соответствующий контент
      const tabId = tab.getAttribute("data-tab");
      showTabContent(tabId);
    });
  });

  // Инициализация поиска
  const searchInput = document.querySelector(".admin-search input");
  if (searchInput) {
    searchInput.addEventListener("input", debounce(searchAdminContent, 300));
  }
}

// Показ содержимого вкладки
function showTabContent(tabId) {
  const contents = document.querySelectorAll(".tab-content");
  contents.forEach((content) => {
    content.style.display = content.id === tabId ? "block" : "none";
  });
}

// Загрузка статистики
async function loadAdminStats() {
  try {
    const response = await fetch("/api/admin/stats");
    const data = await response.json();

    // Обновление DOM с полученными данными
    updateStatsDisplay(data);
  } catch (error) {
    console.error("Ошибка загрузки статистики:", error);
  }
}

// Обновление отображения статистики
function updateStatsDisplay(stats) {
  // Пример обновления элементов
  document.getElementById("total-users").textContent = stats.totalUsers || 0;
  document.getElementById("today-sales").textContent = formatPrice(
    stats.todaySales || 0
  );
  document.getElementById("monthly-sales").textContent = formatPrice(
    stats.monthlySales || 0
  );
}

// Инициализация графиков
function initCharts() {
  // Пример использования Chart.js (нужно подключить библиотеку)
  if (typeof Chart !== "undefined") {
    const ctx = document.getElementById("salesChart");
    if (ctx) {
      new Chart(ctx.getContext("2d"), {
        type: "line",
        data: {
          labels: ["Янв", "Фев", "Мар", "Апр", "Май", "Июн"],
          datasets: [
            {
              label: "Продажи",
              data: [1200, 1900, 1500, 2100, 1800, 2400],
              borderColor: "#3498db",
              backgroundColor: "rgba(52, 152, 219, 0.1)",
              fill: true,
            },
          ],
        },
        options: {
          responsive: true,
          plugins: {
            legend: {
              position: "top",
            },
          },
        },
      });
    }
  }
}

// Поиск в админ-панели
function searchAdminContent(query) {
  const searchTerm = query.toLowerCase();
  const tableRows = document.querySelectorAll(".admin-table tbody tr");

  tableRows.forEach((row) => {
    const rowText = row.textContent.toLowerCase();
    row.style.display = rowText.includes(searchTerm) ? "" : "none";
  });
}

// Дебаунс для поиска
function debounce(func, wait) {
  let timeout;
  return function executedFunction(...args) {
    const later = () => {
      clearTimeout(timeout);
      func(...args);
    };
    clearTimeout(timeout);
    timeout = setTimeout(later, wait);
  };
}

// Управление книгами
async function updateBookStatus(bookId, status) {
  try {
    const response = await fetch(`/api/admin/book/${bookId}/status`, {
      method: "PUT",
      headers: {
        "Content-Type": "application/json",
      },
      body: JSON.stringify({ status: status }),
    });

    const data = await response.json();
    if (data.success) {
      showNotification("Статус книги обновлен", "success");
      // Обновить интерфейс
      updateBookRow(bookId, status);
    }
  } catch (error) {
    console.error("Ошибка обновления статуса:", error);
    showNotification("Ошибка обновления статуса", "error");
  }
}

function updateBookRow(bookId, status) {
  const row = document.querySelector(`tr[data-book-id="${bookId}"]`);
  if (row) {
    const statusCell = row.querySelector(".book-status");
    if (statusCell) {
      statusCell.textContent = status ? "✓ В наличии" : "✗ Нет в наличии";
      statusCell.style.color = status ? "#27ae60" : "#e74c3c";
    }
  }
}

// Управление пользователями
async function toggleUserStatus(userId, active) {
  if (
    confirm(
      `Вы уверены, что хотите ${
        active ? "активировать" : "деактивировать"
      } этого пользователя?`
    )
  ) {
    try {
      const response = await fetch(`/api/admin/user/${userId}/status`, {
        method: "PUT",
        headers: {
          "Content-Type": "application/json",
        },
        body: JSON.stringify({ active: active }),
      });

      const data = await response.json();
      if (data.success) {
        showNotification(
          `Пользователь ${active ? "активирован" : "деактивирован"}`,
          "success"
        );
        location.reload();
      }
    } catch (error) {
      console.error("Ошибка обновления статуса пользователя:", error);
      showNotification("Ошибка обновления статуса", "error");
    }
  }
}

// Экспорт данных
async function exportData(type) {
  try {
    const response = await fetch(`/api/admin/export/${type}`);
    const data = await response.json();

    if (data.success && data.url) {
      // Скачивание файла
      const link = document.createElement("a");
      link.href = data.url;
      link.download = `export-${type}-${new Date()
        .toISOString()
        .slice(0, 10)}.${data.format || "json"}`;
      document.body.appendChild(link);
      link.click();
      document.body.removeChild(link);
    }
  } catch (error) {
    console.error("Ошибка экспорта:", error);
    showNotification("Ошибка экспорта данных", "error");
  }
}

// Массовые операции
function selectAllRows() {
  const checkboxes = document.querySelectorAll(".row-select");
  const selectAll = document.getElementById("select-all");

  checkboxes.forEach((checkbox) => {
    checkbox.checked = selectAll.checked;
  });
}

async function performBulkAction(action) {
  const selectedIds = [];
  document.querySelectorAll(".row-select:checked").forEach((checkbox) => {
    selectedIds.push(checkbox.value);
  });

  if (selectedIds.length === 0) {
    showNotification("Выберите хотя бы один элемент", "warning");
    return;
  }

  if (
    confirm(
      `Выполнить действие "${action}" для ${selectedIds.length} элементов?`
    )
  ) {
    try {
      const response = await fetch("/api/admin/bulk-action", {
        method: "POST",
        headers: {
          "Content-Type": "application/json",
        },
        body: JSON.stringify({
          action: action,
          ids: selectedIds,
        }),
      });

      const data = await response.json();
      if (data.success) {
        showNotification(
          `Действие выполнено для ${selectedIds.length} элементов`,
          "success"
        );
        location.reload();
      }
    } catch (error) {
      console.error("Ошибка выполнения массового действия:", error);
      showNotification("Ошибка выполнения действия", "error");
    }
  }
}

// Вспомогательные функции
function showNotification(message, type = "info") {
  // Используем функцию из main.js или создаем свою
  if (window.BookStore && window.BookStore.showNotification) {
    window.BookStore.showNotification(message, type);
  } else {
    alert(message);
  }
}

function formatPrice(price) {
  // Используем функцию из main.js или создаем свою
  if (window.BookStore && window.BookStore.formatPrice) {
    return window.BookStore.formatPrice(price);
  }
  return "$" + parseFloat(price).toFixed(2);
}
