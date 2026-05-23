// main.js — BiteBazaar frontend helpers

// ── Toast Notification ──────────────────────────────────────
function showToast(message, duration = 2800) {
  let toast = document.getElementById("toast");
  if (!toast) {
    toast = document.createElement("div");
    toast.id = "toast";
    document.body.appendChild(toast);
  }
  toast.textContent = message;
  toast.classList.add("show");
  setTimeout(() => toast.classList.remove("show"), duration);
}

// ── Cart Count Update ───────────────────────────────────────
function updateCartCount(count) {
  const badge = document.querySelector(".cart-badge");
  if (badge) {
    badge.textContent = count;
    badge.style.transform = "scale(1.4)";
    setTimeout(() => (badge.style.transform = "scale(1)"), 200);
  }
}

// ── Add to Cart (AJAX) ──────────────────────────────────────
document.addEventListener("DOMContentLoaded", () => {
  // Get CSRF token from cookie
  function getCsrf() {
    const match = document.cookie.match(/csrftoken=([^;]+)/);
    return match ? match[1] : "";
  }

  // Attach listeners to all "Add to Cart" buttons
  document.querySelectorAll(".add-btn").forEach((btn) => {
    btn.addEventListener("click", async () => {
      const itemId = btn.dataset.itemId;
      const url = `/cart/add/${itemId}/`;

      try {
        const res = await fetch(url, {
          method: "POST",
          headers: {
            "X-CSRFToken": getCsrf(),
            "Content-Type": "application/json",
          },
        });

        const data = await res.json();

        if (data.success) {
          // Visual feedback on button
          const original = btn.textContent;
          btn.textContent = "✓ Added!";
          btn.classList.add("added");
          setTimeout(() => {
            btn.textContent = original;
            btn.classList.remove("added");
          }, 1500);

          // Update cart badge in navbar
          updateCartCount(data.total_items);
          showToast("🛒 Item added to cart!");
        } else {
          showToast("⚠ " + (data.message || "Could not add item."));
        }
      } catch (err) {
        showToast("❌ Network error. Please try again.");
      }
    });
  });
});
