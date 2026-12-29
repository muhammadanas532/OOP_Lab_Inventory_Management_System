(function () {
  const { apiRequest, escapeHtml, formatRs, showToast, confirmModal, setLoading, setEmpty, setError } = window.SI;

  const kpiEl = document.getElementById("val-kpis");
  const catWrap = document.getElementById("val-categories");
  const itemsWrap = document.getElementById("val-items");
  const bulkSelect = document.getElementById("bp-cat");
  const bulkForm = document.getElementById("bulk-price-form");

  async function loadValuation() {
    setLoading(itemsWrap, "Calculating inventory valuation...");
    try {
      const [cats, val] = await Promise.all([
        apiRequest("/api/products/categories"),
        apiRequest("/api/products/valuation"),
      ]);
      bulkSelect.innerHTML = '<option value="All">All Categories</option>' +
        (cats.categories || []).map(function (c) {
          return '<option value="' + escapeHtml(c) + '">' + escapeHtml(c) + "</option>";
        }).join("");

      kpiEl.innerHTML =
        '<div class="kpi-card"><div class="kpi-label">Cost Value</div><div class="kpi-value">' + escapeHtml(formatRs(val.total_cost_value)) + "</div></div>" +
        '<div class="kpi-card"><div class="kpi-label">Retail Value</div><div class="kpi-value">' + escapeHtml(formatRs(val.total_retail_value)) + "</div></div>" +
        '<div class="kpi-card"><div class="kpi-label">Polymorphic Value</div><div class="kpi-value">' + escapeHtml(formatRs(val.total_polymorphic_value)) + '</div><div class="kpi-sub">Uses subclass calculate_value()</div></div>' +
        '<div class="kpi-card"><div class="kpi-label">Potential Profit</div><div class="kpi-value">' + escapeHtml(formatRs(val.potential_profit)) + "</div></div>";

      const catKeys = Object.keys(val.by_category || {});
      if (!catKeys.length) {
        setEmpty(catWrap, "No category data available.");
      } else {
        const catRows = catKeys.map(function (cat) {
          const info = val.by_category[cat];
          return (
            "<tr>" +
              "<td><strong>" + escapeHtml(cat) + "</strong></td>" +
              '<td class="num">' + info.count + "</td>" +
              '<td class="num">' + info.units + "</td>" +
              '<td class="num">' + escapeHtml(formatRs(info.cost_value)) + "</td>" +
              '<td class="num">' + escapeHtml(formatRs(info.retail_value)) + "</td>" +
            "</tr>"
          );
        }).join("");
        catWrap.innerHTML =
          '<div class="table-wrap"><table><thead><tr>' +
            '<th>Category</th><th class="num">Products</th><th class="num">Units</th><th class="num">Cost Value</th><th class="num">Retail Value</th>' +
          "</tr></thead><tbody>" + catRows + "</tbody></table></div>";
      }

      const items = val.items || [];
      if (!items.length) {
        setEmpty(itemsWrap, "No products to value.");
      } else {
        const itemRows = items.map(function (item) {
          return (
            "<tr>" +
              "<td><strong>" + escapeHtml(item.product_id) + "</strong></td>" +
              "<td>" + escapeHtml(item.name) + "</td>" +
              "<td>" + escapeHtml(item.type) + "</td>" +
              "<td>" + escapeHtml(item.category) + "</td>" +
              '<td class="num">' + item.quantity + "</td>" +
              '<td class="num">' + escapeHtml(formatRs(item.cost_value)) + "</td>" +
              '<td class="num">' + escapeHtml(formatRs(item.retail_value)) + "</td>" +
              '<td class="num">' + escapeHtml(formatRs(item.polymorphic_value)) + "</td>" +
              '<td class="num">' + escapeHtml(formatRs(item.potential_profit)) + "</td>" +
            "</tr>"
          );
        }).join("");
        itemsWrap.innerHTML =
          '<div class="table-wrap"><table><thead><tr>' +
            '<th>ID</th><th>Product</th><th>Type</th><th>Category</th><th class="num">Qty</th>' +
            '<th class="num">Cost Value</th><th class="num">Retail Value</th><th class="num">Poly Value</th><th class="num">Pot. Profit</th>' +
          "</tr></thead><tbody>" + itemRows + "</tbody></table></div>";
      }
    } catch (err) {
      setError(itemsWrap, err.message);
    }
  }

  bulkForm.addEventListener("submit", async function (evt) {
    evt.preventDefault();
    const category = bulkSelect.value;
    const percent = Number(document.getElementById("bp-percent").value);
    const ok = await confirmModal(
      "Bulk Price Adjustment",
      "Adjust selling prices for " + category + " by " + percent + "%?"
    );
    if (!ok) return;
    try {
      const res = await apiRequest("/api/products/bulk-price", {
        method: "POST",
        body: { category: category, percent: percent },
      });
      showToast("Updated prices for " + res.updated_count + " product(s).", "success");
      loadValuation();
    } catch (err) {
      showToast(err.message, "error");
    }
  });

  document.addEventListener("DOMContentLoaded", loadValuation);
})();
