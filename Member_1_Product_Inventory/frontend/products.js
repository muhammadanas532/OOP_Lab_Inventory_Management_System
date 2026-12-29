(function () {
  const { apiRequest, escapeHtml, formatRs, showToast, confirmModal, setLoading, setEmpty, setError, clearFormErrors, setFieldError } = window.SI;

  const form = document.getElementById("product-form");
  const tableWrap = document.getElementById("products-table-wrap");
  const typeSelect = document.getElementById("p-type");
  const catSelect = document.getElementById("p-category");
  const filterCat = document.getElementById("filter-cat");
  const preview = document.getElementById("product-margin-preview");
  const editIdInput = document.getElementById("editing-product-id");
  const cancelBtn = document.getElementById("product-cancel-btn");
  const submitBtn = document.getElementById("product-submit-btn");
  const formTitle = document.getElementById("product-form-title");

  let categories = [];
  let cachedProducts = [];

  function syncTypeFields() {
    const t = typeSelect.value;
    document.getElementById("field-warranty").hidden = t !== "ElectronicProduct";
    document.getElementById("field-expiry").hidden = t !== "PerishableProduct";
    document.getElementById("field-sku").hidden = t !== "TrackedProduct";
    document.getElementById("field-promo").hidden = t !== "TrackedProduct";
  }

  function updatePreview() {
    const cost = Number(document.getElementById("p-purchase").value || 0);
    const sell = Number(document.getElementById("p-selling").value || 0);
    const qty = Number(document.getElementById("p-qty").value || 0);
    const margin = sell - cost;
    const stockVal = cost * qty;
    preview.textContent =
      "Unit Margin: " + formatRs(margin) +
      " | Total Cost Value: " + formatRs(stockVal) +
      " | Potential Profit: " + formatRs(margin * qty);
  }

  function resetForm() {
    form.reset();
    clearFormErrors(form);
    editIdInput.value = "";
    typeSelect.disabled = false;
    formTitle.textContent = "Add New Product";
    submitBtn.textContent = "Save Product";
    cancelBtn.hidden = true;
    syncTypeFields();
    updatePreview();
  }

  async function loadCategories() {
    const data = await apiRequest("/api/products/categories");
    categories = data.categories || [];
    catSelect.innerHTML = categories.map(function (c) {
      return '<option value="' + escapeHtml(c) + '">' + escapeHtml(c) + "</option>";
    }).join("");
    filterCat.innerHTML = '<option value="All">All Categories</option>' + categories.map(function (c) {
      return '<option value="' + escapeHtml(c) + '">' + escapeHtml(c) + "</option>";
    }).join("");
  }

  async function loadProducts() {
    setLoading(tableWrap, "Loading products...");
    const params = new URLSearchParams({
      q: document.getElementById("filter-q").value.trim(),
      category: filterCat.value,
      low_stock: document.getElementById("filter-stock").value,
      sort: document.getElementById("filter-sort").value,
      order: document.getElementById("filter-order").value,
    });
    try {
      const data = await apiRequest("/api/products?" + params.toString());
      cachedProducts = data.products || [];
      if (!cachedProducts.length) {
        setEmpty(tableWrap, "No products match the current filters.");
        return;
      }
      let rows = cachedProducts.map(function (p) {
        const statusBadge = p.is_low_stock
          ? '<span class="badge badge-warn">Low Stock</span>'
          : '<span class="badge badge-ok">In Stock</span>';
        let extra = "";
        if (p.__type__ === "ElectronicProduct") extra = "Warranty: " + escapeHtml(p.warranty_months) + "m";
        else if (p.__type__ === "PerishableProduct") extra = "Exp: " + escapeHtml(p.expiry_date);
        else if (p.__type__ === "TrackedProduct") extra = "SKU: " + escapeHtml(p.sku) + " (" + escapeHtml(p.discount_percent) + "% off)";
        return (
          "<tr>" +
            "<td><strong>" + escapeHtml(p.product_id) + "</strong></td>" +
            "<td>" + escapeHtml(p.name) + (extra ? '<div style="font-size:11px;color:#64748b">' + extra + "</div>" : "") + "</td>" +
            "<td>" + escapeHtml(p.__type__) + "</td>" +
            "<td>" + escapeHtml(p.category) + "</td>" +
            '<td class="num">' + escapeHtml(formatRs(p.purchase_price)) + "</td>" +
            '<td class="num">' + escapeHtml(formatRs(p.selling_price)) + "</td>" +
            '<td class="num">' + escapeHtml(p.quantity) + " / " + escapeHtml(p.minimum_stock) + "</td>" +
            "<td>" + statusBadge + "</td>" +
            '<td class="btn-row">' +
              '<button type="button" class="btn btn-secondary btn-sm" data-edit="' + escapeHtml(p.product_id) + '">Edit</button>' +
              '<button type="button" class="btn btn-danger btn-sm" data-delete="' + escapeHtml(p.product_id) + '">Delete</button>' +
            "</td>" +
          "</tr>"
        );
      }).join("");
      tableWrap.innerHTML =
        '<div class="table-wrap"><table><thead><tr>' +
          "<th>ID</th><th>Name</th><th>Type</th><th>Category</th>" +
          '<th class="num">Purchase</th><th class="num">Selling</th><th class="num">Qty / Min</th>' +
          "<th>Status</th><th>Actions</th>" +
        "</tr></thead><tbody>" + rows + "</tbody></table></div>";
    } catch (err) {
      setError(tableWrap, err.message);
    }
  }

  function startEdit(productId) {
    const p = cachedProducts.find(function (item) { return item.product_id === productId; });
    if (!p) return;
    editIdInput.value = p.product_id;
    typeSelect.value = p.__type__ || "Product";
    typeSelect.disabled = true;
    syncTypeFields();
    document.getElementById("p-name").value = p.name;
    catSelect.value = p.category;
    document.getElementById("p-purchase").value = p.purchase_price;
    document.getElementById("p-selling").value = p.selling_price;
    document.getElementById("p-qty").value = p.quantity;
    document.getElementById("p-min").value = p.minimum_stock;
    if (p.warranty_months !== undefined) document.getElementById("p-warranty").value = p.warranty_months;
    if (p.expiry_date) document.getElementById("p-expiry").value = p.expiry_date;
    if (p.sku) document.getElementById("p-sku").value = p.sku;
    if (p.discount_percent !== undefined) document.getElementById("p-promo").value = p.discount_percent;
    formTitle.textContent = "Edit Product " + p.product_id;
    submitBtn.textContent = "Update Product";
    cancelBtn.hidden = false;
    updatePreview();
    form.scrollIntoView({ behavior: "smooth" });
  }

  form.addEventListener("submit", async function (evt) {
    evt.preventDefault();
    clearFormErrors(form);
    const name = document.getElementById("p-name").value.trim();
    const purchase = Number(document.getElementById("p-purchase").value);
    const selling = Number(document.getElementById("p-selling").value);
    const qty = Number(document.getElementById("p-qty").value);
    const minStock = Number(document.getElementById("p-min").value);
    let valid = true;
    if (!name) { setFieldError(form, "name", "Name is required."); valid = false; }
    if (isNaN(purchase) || purchase < 0) { setFieldError(form, "purchase_price", "Enter 0 or higher."); valid = false; }
    if (isNaN(selling) || selling < 0) { setFieldError(form, "selling_price", "Enter 0 or higher."); valid = false; }
    if (!Number.isInteger(qty) || qty < 0) { setFieldError(form, "quantity", "Whole number >= 0 required."); valid = false; }
    if (!Number.isInteger(minStock) || minStock < 0) { setFieldError(form, "minimum_stock", "Whole number >= 0 required."); valid = false; }
    if (!valid) return;

    const payload = {
      product_type: typeSelect.value,
      name: name,
      category: catSelect.value,
      purchase_price: purchase,
      selling_price: selling,
      quantity: qty,
      minimum_stock: minStock,
    };
    if (payload.product_type === "ElectronicProduct") {
      payload.warranty_months = Number(document.getElementById("p-warranty").value || 0);
    } else if (payload.product_type === "PerishableProduct") {
      payload.expiry_date = document.getElementById("p-expiry").value;
    } else if (payload.product_type === "TrackedProduct") {
      payload.sku = document.getElementById("p-sku").value.trim();
      payload.discount_percent = Number(document.getElementById("p-promo").value || 0);
    }

    try {
      const editingId = editIdInput.value;
      if (editingId) {
        await apiRequest("/api/products/" + encodeURIComponent(editingId), { method: "PUT", body: payload });
        showToast("Product " + editingId + " updated.", "success");
      } else {
        await apiRequest("/api/products", { method: "POST", body: payload });
        showToast("Product added.", "success");
      }
      resetForm();
      loadProducts();
    } catch (err) {
      showToast(err.message, "error");
    }
  });

  tableWrap.addEventListener("click", async function (evt) {
    const editBtn = evt.target.closest("[data-edit]");
    const delBtn = evt.target.closest("[data-delete]");
    if (editBtn) {
      startEdit(editBtn.getAttribute("data-edit"));
    } else if (delBtn) {
      const pid = delBtn.getAttribute("data-delete");
      const ok = await confirmModal("Delete Product", "Delete product " + pid + "? This cannot be undone.");
      if (!ok) return;
      try {
        await apiRequest("/api/products/" + encodeURIComponent(pid), { method: "DELETE" });
        showToast("Product " + pid + " deleted.", "success");
        loadProducts();
      } catch (err) {
        showToast(err.message, "error");
      }
    }
  });

  typeSelect.addEventListener("change", syncTypeFields);
  cancelBtn.addEventListener("click", resetForm);
  ["p-purchase", "p-selling", "p-qty"].forEach(function (id) {
    document.getElementById(id).addEventListener("input", updatePreview);
  });
  ["filter-q", "filter-cat", "filter-stock", "filter-sort", "filter-order"].forEach(function (id) {
    document.getElementById(id).addEventListener("input", loadProducts);
    document.getElementById(id).addEventListener("change", loadProducts);
  });

  document.addEventListener("DOMContentLoaded", async function () {
    syncTypeFields();
    try {
      await loadCategories();
      await loadProducts();
    } catch (err) {
      setError(tableWrap, err.message);
    }
  });
})();
