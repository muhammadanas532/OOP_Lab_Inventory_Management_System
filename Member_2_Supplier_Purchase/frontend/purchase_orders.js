(function () {
  const { apiRequest, escapeHtml, formatRs, showToast, confirmModal, setLoading, setEmpty, setError, clearFormErrors, setFieldError } = window.SI;

  const form = document.getElementById("po-form");
  const supplierSelect = document.getElementById("po-supplier");
  const productSelect = document.getElementById("po-product");
  const productText = document.getElementById("po-product-text");
  const noticeEl = document.getElementById("po-module-notice");
  const preview = document.getElementById("po-preview");
  const tableWrap = document.getElementById("po-table-wrap");

  let hasInventory = true;
  let products = [];

  function updatePreview() {
    const qty = Number(document.getElementById("po-qty").value || 0);
    const cost = Number(document.getElementById("po-cost").value || 0);
    const taxRate = Number(document.getElementById("po-tax").value || 0);
    const subtotal = qty * cost;
    const tax = subtotal * (taxRate / 100);
    preview.textContent =
      "Subtotal: " + formatRs(subtotal) +
      " | Estimated Tax: " + formatRs(tax) +
      " | Base Total (before supplier shipping fee): " + formatRs(subtotal + tax);
  }

  async function loadOptions() {
    const [meta, supData] = await Promise.all([
      apiRequest("/api/suppliers/meta"),
      apiRequest("/api/suppliers"),
    ]);
    hasInventory = Boolean(meta.has_inventory_module);
    products = meta.products || [];
    if (!hasInventory) {
      noticeEl.innerHTML = '<div class="notice notice-warn">Receiving orders requires the Inventory module. You can still record supplier orders manually.</div>';
      productSelect.hidden = true;
      productText.hidden = false;
    } else {
      noticeEl.innerHTML = "";
      productSelect.hidden = false;
      productText.hidden = true;
      productSelect.innerHTML = products.map(function (p) {
        return '<option value="' + escapeHtml(p.product_id) + '">' + escapeHtml(p.product_id + " - " + p.name + " (Stock: " + p.quantity + ")") + "</option>";
      }).join("");
      if (products.length) {
        document.getElementById("po-cost").value = products[0].purchase_price;
      }
    }
    const suppliers = supData.suppliers || [];
    supplierSelect.innerHTML = suppliers.map(function (s) {
      return '<option value="' + escapeHtml(s.supplier_id) + '">' + escapeHtml(s.supplier_id + " - " + s.name + " (" + s.__type__ + ")") + "</option>";
    }).join("");
    updatePreview();
  }

  async function loadOrders() {
    setLoading(tableWrap, "Loading purchase orders...");
    const params = new URLSearchParams({
      q: document.getElementById("po-q").value.trim(),
      status: document.getElementById("po-status").value,
      sort: document.getElementById("po-sort").value,
      order: document.getElementById("po-order").value,
    });
    try {
      const data = await apiRequest("/api/purchase-orders?" + params.toString());
      const orders = data.orders || [];
      if (!orders.length) {
        setEmpty(tableWrap, "No purchase orders found.");
        return;
      }
      const rows = orders.map(function (o) {
        let badgeClass = "badge-warn";
        if (o.status === "Received") badgeClass = "badge-ok";
        else if (o.status === "Cancelled") badgeClass = "badge-danger";
        const actions = o.status === "Pending"
          ? '<button type="button" class="btn btn-primary btn-sm" data-receive="' + escapeHtml(o.order_id) + '">Receive</button>' +
            '<button type="button" class="btn btn-danger btn-sm" data-cancel="' + escapeHtml(o.order_id) + '">Cancel</button>'
          : '<span style="font-size:12px;color:#64748b">Closed</span>';
        return (
          "<tr>" +
            "<td><strong>" + escapeHtml(o.order_id) + "</strong></td>" +
            "<td>" + escapeHtml(o.supplier_id) + "</td>" +
            "<td>" + escapeHtml(o.product_id + " - " + o.product_name) + "</td>" +
            '<td class="num">' + escapeHtml(o.quantity) + "</td>" +
            '<td class="num">' + escapeHtml(formatRs(o.unit_cost)) + "</td>" +
            '<td class="num">' + escapeHtml(formatRs(o.tax_amount)) + "</td>" +
            '<td class="num">' + escapeHtml(formatRs(o.shipping_fee)) + "</td>" +
            '<td class="num"><strong>' + escapeHtml(formatRs(o.total_cost)) + "</strong></td>" +
            '<td><span class="badge ' + badgeClass + '">' + escapeHtml(o.status) + "</span></td>" +
            '<td class="btn-row">' + actions + "</td>" +
          "</tr>"
        );
      }).join("");
      tableWrap.innerHTML =
        '<div class="table-wrap"><table><thead><tr>' +
          '<th>Order</th><th>Supplier</th><th>Product</th><th class="num">Qty</th>' +
          '<th class="num">Unit Cost</th><th class="num">Tax</th><th class="num">Shipping</th>' +
          '<th class="num">Total</th><th>Status</th><th>Actions</th>' +
        "</tr></thead><tbody>" + rows + "</tbody></table></div>";
    } catch (err) {
      setError(tableWrap, err.message);
    }
  }

  productSelect.addEventListener("change", function () {
    const p = products.find(function (item) { return item.product_id === productSelect.value; });
    if (p) document.getElementById("po-cost").value = p.purchase_price;
    updatePreview();
  });

  form.addEventListener("submit", async function (evt) {
    evt.preventDefault();
    clearFormErrors(form);
    const qty = Number(document.getElementById("po-qty").value);
    const cost = Number(document.getElementById("po-cost").value);
    const pid = hasInventory ? productSelect.value : productText.value.trim();
    if (!Number.isInteger(qty) || qty <= 0) { setFieldError(form, "quantity", "Quantity must be > 0."); return; }
    if (isNaN(cost) || cost < 0) { setFieldError(form, "unit_cost", "Unit cost cannot be negative."); return; }
    try {
      await apiRequest("/api/purchase-orders", {
        method: "POST",
        body: {
          supplier_id: supplierSelect.value,
          product_id: pid,
          quantity: qty,
          unit_cost: cost,
          tax_rate: Number(document.getElementById("po-tax").value || 0),
        },
      });
      showToast("Purchase order created.", "success");
      loadOrders();
    } catch (err) {
      showToast(err.message, "error");
    }
  });

  tableWrap.addEventListener("click", async function (evt) {
    const recvBtn = evt.target.closest("[data-receive]");
    const cancelBtn = evt.target.closest("[data-cancel]");
    if (recvBtn) {
      const oid = recvBtn.getAttribute("data-receive");
      const ok = await confirmModal("Receive Order", "Receive " + oid + " and add its quantity to inventory stock?");
      if (!ok) return;
      try {
        await apiRequest("/api/purchase-orders/" + encodeURIComponent(oid) + "/receive", { method: "POST" });
        showToast("Order " + oid + " received and stock replenished.", "success");
        await loadOptions();
        await loadOrders();
      } catch (err) {
        showToast(err.message, "error");
      }
    } else if (cancelBtn) {
      const oid = cancelBtn.getAttribute("data-cancel");
      const ok = await confirmModal("Cancel Order", "Cancel purchase order " + oid + "? Finished orders cannot be reopened.");
      if (!ok) return;
      try {
        await apiRequest("/api/purchase-orders/" + encodeURIComponent(oid) + "/cancel", { method: "POST" });
        showToast("Order " + oid + " cancelled.", "success");
        loadOrders();
      } catch (err) {
        showToast(err.message, "error");
      }
    }
  });

  ["po-qty", "po-cost", "po-tax"].forEach(function (id) {
    document.getElementById(id).addEventListener("input", updatePreview);
  });
  ["po-q", "po-status", "po-sort", "po-order"].forEach(function (id) {
    document.getElementById(id).addEventListener("input", loadOrders);
    document.getElementById(id).addEventListener("change", loadOrders);
  });

  document.addEventListener("DOMContentLoaded", async function () {
    try {
      await loadOptions();
      await loadOrders();
    } catch (err) {
      setError(tableWrap, err.message);
    }
  });
})();
