(function () {
  const { apiRequest, escapeHtml, showToast, confirmModal, setLoading, setEmpty, setError, clearFormErrors, setFieldError } = window.SI;

  const form = document.getElementById("supplier-form");
  const typeSelect = document.getElementById("sup-type");
  const specSelect = document.getElementById("sup-specialty");
  const filterSpec = document.getElementById("sup-filter-spec");
  const editIdEl = document.getElementById("editing-supplier-id");
  const titleEl = document.getElementById("supplier-form-title");
  const submitBtn = document.getElementById("sup-submit-btn");
  const cancelBtn = document.getElementById("sup-cancel-btn");
  const tableWrap = document.getElementById("suppliers-table-wrap");
  let cached = [];

  function syncTypeFields() {
    const t = typeSelect.value;
    document.getElementById("sup-field-city").hidden = t !== "LocalSupplier";
    const intl = t === "InternationalSupplier" || t === "VerifiedInternationalSupplier";
    document.getElementById("sup-field-country").hidden = !intl;
    document.getElementById("sup-field-customs").hidden = !intl;
    const ver = t === "VerifiedInternationalSupplier";
    document.getElementById("sup-field-verified").hidden = !ver;
    document.getElementById("sup-field-audit").hidden = !ver;
  }

  function resetForm() {
    form.reset();
    clearFormErrors(form);
    editIdEl.value = "";
    typeSelect.disabled = false;
    titleEl.textContent = "Add New Supplier";
    submitBtn.textContent = "Save Supplier";
    cancelBtn.hidden = true;
    syncTypeFields();
  }

  async function loadMeta() {
    const meta = await apiRequest("/api/suppliers/meta");
    const specs = meta.specialties || [];
    specSelect.innerHTML = specs.map(function (s) {
      return '<option value="' + escapeHtml(s) + '">' + escapeHtml(s) + "</option>";
    }).join("");
    filterSpec.innerHTML = '<option value="All">All Specialties</option>' + specs.map(function (s) {
      return '<option value="' + escapeHtml(s) + '">' + escapeHtml(s) + "</option>";
    }).join("");
  }

  async function loadSuppliers() {
    setLoading(tableWrap, "Loading suppliers...");
    const params = new URLSearchParams({
      q: document.getElementById("sup-q").value.trim(),
      specialty: filterSpec.value,
      type: document.getElementById("sup-filter-type").value,
      sort: document.getElementById("sup-sort").value,
      order: document.getElementById("sup-order").value,
    });
    try {
      const data = await apiRequest("/api/suppliers?" + params.toString());
      cached = data.suppliers || [];
      if (!cached.length) {
        setEmpty(tableWrap, "No suppliers match the current filters.");
        return;
      }
      const rows = cached.map(function (s) {
        let extra = "";
        if (s.__type__ === "LocalSupplier") extra = "City: " + escapeHtml(s.city);
        else if (s.__type__ === "InternationalSupplier") extra = escapeHtml(s.country) + " (" + escapeHtml(s.customs_rate) + "% customs)";
        else if (s.__type__ === "VerifiedInternationalSupplier") extra = escapeHtml(s.country) + " | " + escapeHtml(s.verified_by);
        return (
          "<tr>" +
            "<td><strong>" + escapeHtml(s.supplier_id) + "</strong></td>" +
            "<td>" + escapeHtml(s.name) + (extra ? '<div style="font-size:11px;color:#64748b">' + extra + "</div>" : "") + "</td>" +
            "<td>" + escapeHtml(s.__type__) + "</td>" +
            "<td>" + escapeHtml(s.specialty) + "</td>" +
            "<td>" + escapeHtml(s.phone) + "</td>" +
            "<td>" + escapeHtml(s.email) + "</td>" +
            "<td>" + escapeHtml(s.address) + "</td>" +
            '<td class="btn-row">' +
              '<button type="button" class="btn btn-secondary btn-sm" data-edit="' + escapeHtml(s.supplier_id) + '">Edit</button>' +
              '<button type="button" class="btn btn-danger btn-sm" data-delete="' + escapeHtml(s.supplier_id) + '">Delete</button>' +
            "</td>" +
          "</tr>"
        );
      }).join("");
      tableWrap.innerHTML =
        '<div class="table-wrap"><table><thead><tr>' +
          "<th>ID</th><th>Name</th><th>Type</th><th>Specialty</th><th>Phone</th><th>Email</th><th>Address</th><th>Actions</th>" +
        "</tr></thead><tbody>" + rows + "</tbody></table></div>";
    } catch (err) {
      setError(tableWrap, err.message);
    }
  }

  form.addEventListener("submit", async function (evt) {
    evt.preventDefault();
    clearFormErrors(form);
    const name = document.getElementById("sup-name").value.trim();
    const phone = document.getElementById("sup-phone").value.trim();
    const email = document.getElementById("sup-email").value.trim();
    const address = document.getElementById("sup-address").value.trim();
    let ok = true;
    if (!name) { setFieldError(form, "name", "Name is required."); ok = false; }
    if (!phone) { setFieldError(form, "phone", "Phone is required."); ok = false; }
    if (!email || !email.includes("@")) { setFieldError(form, "email", "Valid email is required."); ok = false; }
    if (!address) { setFieldError(form, "address", "Address is required."); ok = false; }
    if (!ok) return;

    const payload = {
      supplier_type: typeSelect.value,
      name: name,
      phone: phone,
      email: email,
      address: address,
      specialty: specSelect.value,
    };
    if (payload.supplier_type === "LocalSupplier") {
      payload.city = document.getElementById("sup-city").value.trim();
    } else if (payload.supplier_type === "InternationalSupplier" || payload.supplier_type === "VerifiedInternationalSupplier") {
      payload.country = document.getElementById("sup-country").value.trim();
      payload.customs_rate = Number(document.getElementById("sup-customs").value || 0);
    }
    if (payload.supplier_type === "VerifiedInternationalSupplier") {
      payload.verified_by = document.getElementById("sup-verified").value.trim();
      payload.audit_note = document.getElementById("sup-audit").value.trim();
    }

    try {
      const editId = editIdEl.value;
      if (editId) {
        await apiRequest("/api/suppliers/" + encodeURIComponent(editId), { method: "PUT", body: payload });
        showToast("Supplier " + editId + " updated.", "success");
      } else {
        await apiRequest("/api/suppliers", { method: "POST", body: payload });
        showToast("Supplier added.", "success");
      }
      resetForm();
      loadSuppliers();
    } catch (err) {
      showToast(err.message, "error");
    }
  });

  tableWrap.addEventListener("click", async function (evt) {
    const editBtn = evt.target.closest("[data-edit]");
    const delBtn = evt.target.closest("[data-delete]");
    if (editBtn) {
      const sid = editBtn.getAttribute("data-edit");
      const s = cached.find(function (item) { return item.supplier_id === sid; });
      if (!s) return;
      editIdEl.value = s.supplier_id;
      typeSelect.value = s.__type__;
      typeSelect.disabled = true;
      syncTypeFields();
      document.getElementById("sup-name").value = s.name;
      document.getElementById("sup-phone").value = s.phone;
      document.getElementById("sup-email").value = s.email;
      document.getElementById("sup-address").value = s.address;
      specSelect.value = s.specialty;
      if (s.city) document.getElementById("sup-city").value = s.city;
      if (s.country) document.getElementById("sup-country").value = s.country;
      if (s.customs_rate !== undefined) document.getElementById("sup-customs").value = s.customs_rate;
      if (s.verified_by) document.getElementById("sup-verified").value = s.verified_by;
      if (s.audit_note) document.getElementById("sup-audit").value = s.audit_note;
      titleEl.textContent = "Edit Supplier " + s.supplier_id;
      submitBtn.textContent = "Update Supplier";
      cancelBtn.hidden = false;
      form.scrollIntoView({ behavior: "smooth" });
    } else if (delBtn) {
      const sid = delBtn.getAttribute("data-delete");
      const ok = await confirmModal("Delete Supplier", "Delete supplier " + sid + "? Linked purchase orders will block deletion.");
      if (!ok) return;
      try {
        await apiRequest("/api/suppliers/" + encodeURIComponent(sid), { method: "DELETE" });
        showToast("Supplier " + sid + " deleted.", "success");
        loadSuppliers();
      } catch (err) {
        showToast(err.message, "error");
      }
    }
  });

  typeSelect.addEventListener("change", syncTypeFields);
  cancelBtn.addEventListener("click", resetForm);
  ["sup-q", "sup-filter-spec", "sup-filter-type", "sup-sort", "sup-order"].forEach(function (id) {
    document.getElementById(id).addEventListener("input", loadSuppliers);
    document.getElementById(id).addEventListener("change", loadSuppliers);
  });

  document.addEventListener("DOMContentLoaded", async function () {
    syncTypeFields();
    try {
      await loadMeta();
      await loadSuppliers();
    } catch (err) {
      setError(tableWrap, err.message);
    }
  });
})();
