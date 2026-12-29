(function () {
  const { apiRequest, escapeHtml, showToast, setLoading, setEmpty, setError, clearFormErrors, setFieldError } = window.SI;

  const productSelect = document.getElementById("s-product");
  const stockInfo = document.getElementById("stock-available-info");
  const form = document.getElementById("stock-form");
  const lowWrap = document.getElementById("low-stock-wrap");
  const kpiWrap = document.getElementById("stock-kpis");
  const asciiEl = document.getElementById("ascii-stock-chart");
  let products = [];

  function updateStockInfo() {
    const p = products.find(function (item) { return item.product_id === productSelect.value; });
    if (!p) {
      stockInfo.textContent = "Select a product to view available stock.";
      return;
    }
    stockInfo.textContent =
      p.name + " — Current Stock: " + p.quantity + " units | Minimum Required: " + p.minimum_stock + " units" +
      (p.is_low_stock ? " (LOW STOCK)" : "");
  }

  async function refresh() {
    setLoading(lowWrap, "Loading stock alerts...");
    try {
      const [allData, lowData] = await Promise.all([
        apiRequest("/api/products"),
        apiRequest("/api/products/low-stock"),
      ]);
      products = allData.products || [];
      const lowItems = lowData.products || [];
      const totalUnits = products.reduce(function (acc, p) { return acc + Number(p.quantity || 0); }, 0);
      kpiWrap.innerHTML =
        '<div class="kpi-card"><div class="kpi-label">Total Products</div><div class="kpi-value">' + products.length + "</div></div>" +
        '<div class="kpi-card"><div class="kpi-label">Total Units</div><div class="kpi-value">' + totalUnits + "</div></div>" +
        '<div class="kpi-card"><div class="kpi-label">Low-Stock Alerts</div><div class="kpi-value">' + lowItems.length + '</div><div class="kpi-sub">Quantity &lt;= minimum stock</div></div>';

      const prevValue = productSelect.value;
      productSelect.innerHTML = products.map(function (p) {
        return '<option value="' + escapeHtml(p.product_id) + '">' + escapeHtml(p.product_id + " - " + p.name + " (" + p.quantity + " in stock)") + "</option>";
      }).join("");
      if (prevValue && products.some(function (p) { return p.product_id === prevValue; })) {
        productSelect.value = prevValue;
      }
      updateStockInfo();
      asciiEl.textContent = lowData.ascii_chart || "";

      if (!lowItems.length) {
        setEmpty(lowWrap, "All products are above their minimum stock threshold.");
        return;
      }
      const rows = lowItems.map(function (p) {
        const ref = Math.max(p.minimum_stock * 2, 1);
        const pct = Math.min(100, Math.round((p.quantity / ref) * 100));
        const fillClass = p.quantity === 0 ? "out" : "low";
        const badge = p.quantity === 0
          ? '<span class="badge badge-danger">Out of Stock</span>'
          : '<span class="badge badge-warn">Low Stock</span>';
        return (
          "<tr>" +
            "<td><strong>" + escapeHtml(p.product_id) + "</strong></td>" +
            "<td>" + escapeHtml(p.name) + "</td>" +
            "<td>" + escapeHtml(p.category) + "</td>" +
            '<td class="num">' + escapeHtml(p.quantity) + "</td>" +
            '<td class="num">' + escapeHtml(p.minimum_stock) + "</td>" +
            '<td><span class="stock-bar-track"><span class="stock-bar-fill ' + fillClass + '" style="width:' + pct + '%"></span></span></td>' +
            "<td>" + badge + "</td>" +
          "</tr>"
        );
      }).join("");
      lowWrap.innerHTML =
        '<div class="table-wrap"><table><thead><tr>' +
          '<th>ID</th><th>Product</th><th>Category</th><th class="num">Qty</th><th class="num">Min</th><th>Level</th><th>Status</th>' +
        "</tr></thead><tbody>" + rows + "</tbody></table></div>";
    } catch (err) {
      setError(lowWrap, err.message);
    }
  }

  form.addEventListener("submit", async function (evt) {
    evt.preventDefault();
    clearFormErrors(form);
    const pid = productSelect.value;
    const action = document.getElementById("s-action").value;
    const amount = Number(document.getElementById("s-amount").value);
    if (!Number.isInteger(amount) || amount <= 0) {
      setFieldError(form, "amount", "Enter a whole number greater than 0.");
      return;
    }
    try {
      await apiRequest("/api/products/" + encodeURIComponent(pid) + "/stock", {
        method: "POST",
        body: { action: action, amount: amount },
      });
      showToast("Stock updated for " + pid + ".", "success");
      refresh();
    } catch (err) {
      showToast(err.message, "error");
    }
  });

  productSelect.addEventListener("change", updateStockInfo);
  document.addEventListener("DOMContentLoaded", refresh);
})();
