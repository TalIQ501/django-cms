import { withLoader } from "./loadSpinner.js";

export const initialiseDropdowns = (root = document) => {
  const reset = (select) => {
    select.innerHTML = `<option value="">Select...</option>`;
    select.disabled = true;
    if (select.dataset.stayVisible === undefined) {
      hide(select);
    }
    select.dispatchEvent(new Event("change"));
  };

  const enable = (select) => {
    select.disabled = false;
    if (select.dataset.stayVisible === undefined) {
      show(select);
    }
  };

  const hide = (select) => {
    const wrapper = select.closest("[data-field-wrapper]") || select;
    wrapper.classList.add("d-none");
  };

  const show = (select) => {
    const wrapper = select.closest("[data-field-wrapper]") || select;
    wrapper.classList.remove("d-none");
  };

  const populate = (select, items) => {
    let html = `<option value="">Select...</option>`;
    items.forEach((item) => {
      html += `<option value="${item.id}">${item.name}</option>`;
    });
    select.innerHTML = html;
    enable(select);
  };

  const loadOptionsRemote = async (select, url, paramName, value) => {
    reset(select);
    if (!value) return;

    select.disabled = true;

    try {
      const data = await withLoader(async () => {
        const separator = url.includes("?") ? "&" : "?";
        const res = await fetch(`${url}${separator}${paramName}=${value}`);
        return res.json();
      });

      populate(select, data);
    } catch (err) {
      console.error("Load error:", err);
    }
  };

  const loadOptionsLocal = (select, optionsMap, value) => {
    reset(select);
    if (!value) return;

    const items = optionsMap[value] || [];
    populate(select, items);
  };

  const allSelects = root.querySelectorAll("select");

  allSelects.forEach((select) => {
    const parentId = select.dataset.parent;
    const url = select.dataset.source;
    const paramName = select.dataset.param;
    const optionsRaw = select.dataset.options;
    const showWhen = select.dataset.showWhen;

    if (parentId) {
      reset(select);
    }

    if (!parentId) return;

    const parentSelect = root.querySelector(`#${parentId}`);
    if (!parentSelect) return;

    const handleChange = (value) => {
      const shouldLoad = showWhen ? value === showWhen : !!value;

      if (!shouldLoad) {
        reset(select);
        return;
      }

      if (url && paramName) {
        loadOptionsRemote(select, url, paramName, value);
      } else if (optionsRaw) {
        let optionsMap;
        try {
          optionsMap = JSON.parse(optionsRaw);
        } catch (err) {
          console.error("Invalid data-options JSON:", err);
          return;
        }
        loadOptionsLocal(select, optionsMap, value);
      }
    };

    parentSelect.addEventListener("change", (e) => {
      handleChange(e.target.value);
    });
  });
};

document.addEventListener("DOMContentLoaded", () => {
  initialiseDropdowns();
});
