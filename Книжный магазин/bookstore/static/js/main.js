// Основные JavaScript функции

// Инициализация при загрузке страницы
document.addEventListener("DOMContentLoaded", function () {
  // Активация всплывающих подсказок
  initTooltips();

  // Инициализация фильтров
  initFilters();

  // Проверка авторизации для защищенных действий
  checkAuthForActions();
});

// Всплывающие подсказки
function initTooltips() {
  const tooltips = document.querySelectorAll("[data-tooltip]");
  tooltips.forEach((element) => {
    element.addEventListener("mouseenter", showTooltip);
    element.addEventListener("mouseleave", hideTooltip);
  });
}

function showTooltip(event) {
  const tooltipText = event.target.getAttribute("data-tooltip");
  const tooltip = document.createElement("div");
  tooltip.className = "tooltip";
  tooltip.textContent = tooltipText;
  tooltip.style.position = "absolute";
  tooltip.style.background = "rgba(0,0,0,0.8)";
  tooltip.style.color = "white";
  tooltip.style.padding = "5px 10px";
  tooltip.style.borderRadius = "3px";
  tooltip.style.zIndex = "1000";

  const rect = event.target.getBoundingClientRect();
  tooltip.style.left = rect.left + "px";
  tooltip.style.top = rect.top - 30 + "px";

  tooltip.id = "current-tooltip";
  document.body.appendChild(tooltip);
}

function hideTooltip() {
  const tooltip = document.getElementById("current-tooltip");
  if (tooltip) {
    tooltip.remove();
  }
}

// Инициализация фильтров
function initFilters() {
  const filterForms = document.querySelectorAll(".filter-form");
  filterForms.forEach((form) => {
    const inputs = form.querySelectorAll("input, select");
    inputs.forEach((input) => {
      input.addEventListener("change", () => {
        form.submit();
      });
    });
  });
}

// Проверка авторизации
function checkAuthForActions() {
  const protectedButtons = document.querySelectorAll("[data-requires-auth]");
  protectedButtons.forEach((button) => {
    button.addEventListener("click", (event) => {
      if (!button.hasAttribute("data-authenticated")) {
        event.preventDefault();
        if (
          confirm(
            "Для этого действия необходимо войти в систему. Перейти на страницу входа?"
          )
        ) {
          window.location.href = "/login";
        }
      }
    });
  });
}

// Форматирование даты
function formatDate(dateString) {
  const date = new Date(dateString);
  return date.toLocaleDateString("ru-RU", {
    year: "numeric",
    month: "long",
    day: "numeric",
  });
}

// Форматирование цены
function formatPrice(price) {
  return new Intl.NumberFormat("ru-RU", {
    style: "currency",
    currency: "USD",
  }).format(price);
}

// Отправка AJAX запросов
async function sendRequest(url, method = "GET", data = null) {
  const options = {
    method: method,
    headers: {
      "Content-Type": "application/json",
    },
  };

  if (data) {
    options.body = JSON.stringify(data);
  }

  try {
    const response = await fetch(url, options);
    return await response.json();
  } catch (error) {
    console.error("Ошибка при отправке запроса:", error);
    return { success: false, message: "Ошибка сети" };
  }
}

// Уведомления
function showNotification(message, type = "info") {
  const notification = document.createElement("div");
  notification.className = `notification notification-${type}`;
  notification.textContent = message;

  notification.style.position = "fixed";
  notification.style.top = "20px";
  notification.style.right = "20px";
  notification.style.padding = "1rem";
  notification.style.borderRadius = "5px";
  notification.style.color = "white";
  notification.style.zIndex = "10000";
  notification.style.boxShadow = "0 2px 5px rgba(0,0,0,0.2)";

  if (type === "success") {
    notification.style.background = "#27ae60";
  } else if (type === "error") {
    notification.style.background = "#e74c3c";
  } else {
    notification.style.background = "#3498db";
  }

  document.body.appendChild(notification);

  setTimeout(() => {
    notification.remove();
  }, 3000);
}

// Валидация форм
function validateForm(form) {
  const inputs = form.querySelectorAll("[required]");
  let isValid = true;

  inputs.forEach((input) => {
    if (!input.value.trim()) {
      input.style.borderColor = "#e74c3c";
      isValid = false;
    } else {
      input.style.borderColor = "";
    }
  });

  return isValid;
}

// Поиск книг
function searchBooks(query) {
  const bookCards = document.querySelectorAll(".book-card");
  const searchTerm = query.toLowerCase();

  bookCards.forEach((card) => {
    const title = card.querySelector(".book-title").textContent.toLowerCase();
    const author = card.querySelector(".book-author").textContent.toLowerCase();

    if (title.includes(searchTerm) || author.includes(searchTerm)) {
      card.style.display = "block";
    } else {
      card.style.display = "none";
    }
  });
}

// Инициализация поиска
function initSearch() {
  const searchInput = document.getElementById("searchInput");
  if (searchInput) {
    searchInput.addEventListener("input", (event) => {
      searchBooks(event.target.value);
    });
  }
}

// Корзина покупок (упрощенная версия)
const cart = {
  items: [],

  addItem(bookId, title, price, type = "buy") {
    this.items.push({
      id: bookId,
      title: title,
      price: price,
      type: type,
      addedAt: new Date(),
    });
    this.save();
    this.updateBadge();
  },

  removeItem(index) {
    this.items.splice(index, 1);
    this.save();
    this.updateBadge();
  },

  clear() {
    this.items = [];
    this.save();
    this.updateBadge();
  },

  getTotal() {
    return this.items.reduce((sum, item) => sum + parseFloat(item.price), 0);
  },

  save() {
    localStorage.setItem("cart", JSON.stringify(this.items));
  },

  load() {
    const saved = localStorage.getItem("cart");
    if (saved) {
      this.items = JSON.parse(saved);
    }
    this.updateBadge();
  },

  updateBadge() {
    const badge = document.getElementById("cart-badge");
    if (badge) {
      badge.textContent = this.items.length;
      badge.style.display = this.items.length > 0 ? "inline" : "none";
    }
  },
};

// Загрузка корзины при старте
cart.load();

// Экспорт в глобальную область видимости
window.BookStore = {
  cart: cart,
  showNotification: showNotification,
  formatDate: formatDate,
  formatPrice: formatPrice,
};
