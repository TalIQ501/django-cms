document.addEventListener("DOMContentLoaded", function () {
  const categorySelect = document.getElementById("complaint-category");

  const subcategorySelect = document.getElementById("complaint-subcategory");

  const complaintTypeSelect = document.getElementById("complaint-complaint-type");

  categorySelect.addEventListener("change", function () {
    const categoryId = this.value;

    subcategorySelect.innerHTML = `
                <option value="">
                    Select Sub Category
                </option>
            `;

    complaintTypeSelect.innerHTML = `
                <option value="">
                    Select Complaint Type
                </option>
            `;

    if (!categoryId) {
      return;
    }

    fetch(`/complaints/api/subcategories/?category_id=${categoryId}`)
      .then((response) => response.json())

      .then((data) => {
        data.forEach((subcategory) => {
          subcategorySelect.innerHTML += `
                        <option value="${subcategory.id}">
                            ${subcategory.name}
                        </option>
                    `;
        });
      })

      .catch((error) => {
        console.error("Subcategory Fetch Error:", error);
      });
  });

  subcategorySelect.addEventListener("change", function () {
    const subcategoryId = this.value;

    complaintTypeSelect.innerHTML = `
                <option value="">
                    Select Complaint Type
                </option>
            `;

    if (!subcategoryId) {
      return;
    }

    fetch(`/complaints/api/complaint-types/?subcategory_id=${subcategoryId}`)
      .then((response) => response.json())

      .then((data) => {
        data.forEach((type) => {
          complaintTypeSelect.innerHTML += `
                        <option value="${type.id}">
                            ${type.name}
                        </option>
                    `;
        });
      })

      .catch((error) => {
        console.error("Complaint Type Fetch Error:", error);
      });
  });
});
