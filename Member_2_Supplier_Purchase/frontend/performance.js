(function () {
  const { apiRequest, escapeHtml, formatRs, setLoading, setEmpty, setError } = window.SI;

  async function loadPerformance() {
    const kpiEl = document.getElementById("perf-kpis");
    const tableWrap = document.getElementById("perf-table-wrap");
    setLoading(tableWrap, "Loading supplier performance...");
    try {
      const data = await apiRequest("/api/suppliers/performance");
      kpiEl.innerHTML =
        '<div class="kpi-card"><div class="kpi-label">Total Suppliers</div><div class="kpi-value">' + data.total_suppliers + "</div></div>" +
        '<div class="kpi-card"><div class="kpi-label">Total Orders</div><div class="kpi-value">' + data.total_orders + '</div><div class="kpi-sub">Pending: ' + data.pending_orders + " | Cancelled: " + data.cancelled_orders + "</div></div>" +
        '<div class="kpi-card"><div class="kpi-label">Received Orders</div><div class="kpi-value">' + data.received_orders + "</div></div>" +
        '<div class="kpi-card"><div class="kpi-label">Total Spend (Received)</div><div class="kpi-value">' + escapeHtml(formatRs(data.total_spend)) + "</div></div>";

      const rows = data.by_supplier || [];
      if (!rows.length) {
        setEmpty(tableWrap, "No suppliers available yet.");
        return;
      }
      tableWrap.innerHTML =
        '<div class="table-wrap"><table><thead><tr>' +
          '<th>ID</th><th>Supplier</th><th>Type</th><th>Specialty</th>' +
          '<th class="num">Orders</th><th class="num">Received</th><th class="num">Pending</th>' +
          '<th class="num">Units Supplied</th><th class="num">Fee on Rs. 10k</th><th class="num">Total Spend</th>' +
        "</tr></thead><tbody>" +
        rows.map(function (r) {
          return (
            "<tr>" +
              "<td><strong>" + escapeHtml(r.supplier_id) + "</strong></td>" +
              "<td>" + escapeHtml(r.name) + "</td>" +
              "<td>" + escapeHtml(r.type) + "</td>" +
              "<td>" + escapeHtml(r.specialty) + "</td>" +
              '<td class="num">' + r.total_orders + "</td>" +
              '<td class="num">' + r.received_orders + "</td>" +
              '<td class="num">' + r.pending_orders + "</td>" +
              '<td class="num">' + r.units_supplied + "</td>" +
              '<td class="num">' + escapeHtml(formatRs(r.sample_shipping_fee)) + "</td>" +
              '<td class="num"><strong>' + escapeHtml(formatRs(r.total_spend)) + "</strong></td>" +
            "</tr>"
          );
        }).join("") +
        "</tbody></table></div>";
    } catch (err) {
      setError(tableWrap, err.message);
    }
  }

  document.addEventListener("DOMContentLoaded", loadPerformance);
})();
