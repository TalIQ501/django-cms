document.addEventListener("DOMContentLoaded", () => {
  const categorySelect = document.getElementById("complaint-category");
  const subcategorySelect = document.getElementById("complaint-subcategory");
  const typeSelect = document.getElementById("complaint-type");

  // -------------------------
  // CATEGORY → SUBCATEGORY
  // -------------------------
  categorySelect.addEventListener("change", (e) => {
    const categoryId = e.target.value;

    // reset downstream selects
    subcategorySelect.innerHTML = `<option value="">Select Sub Category</option>`;
    typeSelect.innerHTML = `<option value="">Select Complaint Type</option>`;

    if (!categoryId) return;

    fetch(`/complaints/api/subcategories/?category_id=${categoryId}`)
      .then(res => res.json())
      .then(data => {
        let options = `<option value="">Select Sub Category</option>`;

        data.forEach(item => {
          options += `<option value="${item.id}">${item.name}</option>`;
        });

        subcategorySelect.innerHTML = options;
      })
      .catch(err => {
        console.error("Subcategory Fetch Error:", err);
      });
  });

  subcategorySelect.addEventListener("change", (e) => {
    const subcategoryId = e.target.value;

    typeSelect.innerHTML = `<option value="">Select Complaint Type</option>`;
    
    if (!subcategoryId) return;

    fetch(`/complaints/api/types/?subcategory_id=${subcategoryId}`)
      .then(res => res.json())
      .then(data => {
        let options = `<option value="">Select Complaint Type</option>`;

        data.forEach(item => {
          options += `<option value="${item.id}">${item.name}</option>`;
        });

        typeSelect.innerHTML = options;
      })
      .catch(err => {
        console.error("Complaint Type Fetch Error:", err);
      });
  });
});