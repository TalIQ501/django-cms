export const initialiseDropdowns = (root=document) => {
  const reset = (select) => {
    select.innerHTML = `<option value="">Select...</option>`;
    select.disabled = true;
  };

  const enable = (select) => {
    select.disabled = false;
  };

  const loadOptions = async (select, url, paramName, value) => {
    reset(select);

    if (!value) return;

    select.disabled = true;

    try {
      const res = await fetch(`${url}?${paramName}=${value}`);
      const data = await res.json();

      let html = `<option value="">Select...</option>`;

      data.forEach((item) => {
        html += `<option value="${item.id}">${item.name}</option>`;
      });

      select.innerHTML = html;
      enable(select);
    } catch (err) {
      console.error("Load error:", err);
    }
  };

  const allSelects = root.querySelectorAll("select");

  allSelects.forEach((select) => {
    const parentId = select.dataset.parent;
    const url = select.dataset.source;
    const paramName = select.dataset.param;

    if (parentId) {
      reset(select);
    }

    if (!parentId || !url || !paramName) return;

    const parentSelect = root.querySelector(`#${parentId}`);

    if (!parentSelect) return;

    reset(select);

    parentSelect.addEventListener("change", (e) => {
      loadOptions(select, url, paramName, e.target.value);
    });
  });
}

document.addEventListener("DOMContentLoaded", () => {
  initialiseDropdowns()
});
