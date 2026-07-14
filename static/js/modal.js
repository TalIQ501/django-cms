import { initialiseDropdowns } from "./dropdown.js";
import { withLoader } from "./loadSpinner.js";

const n = "formModal";

const modal = new bootstrap.Modal(document.getElementById(n));
const modalBody = document.getElementById(`${n}Body`);
const modalTitle = document.getElementById(`${n}Title`);
const modalSubmitBtn = document.getElementById(`${n}SubmitBtn`);
const modalCancelBtn = document.getElementById(`${n}CancelBtn`);

const renderBody = (html) => {
  modalBody.innerHTML = html;
  initialiseDropdowns(modalBody);
};

const submitForm = async (url) => {
  const form = modalBody.querySelector("form");
  const data = new FormData(form);

  modalSubmitBtn.disabled = true;
  try{
    const res = await withLoader(() =>
      fetch(url, {
        method: "POST",
        headers: { "X-Requested-With": "XMLHttpRequest" },
        body: data,
      }),
    );
  
    if (res.ok) {
      modal.hide();
      window.location.reload();
    } else {
      renderBody(await res.text());
      modalSubmitBtn.onclick = () => submitForm(url);
    }
  } finally {
    modalSubmitBtn.disabled = false;
  }
};

window.openFormModal = async (url, title, options = {}) => {
  const res = await fetch(url, {
    headers: { "X-Requested-With": "XMLHttpRequest" },
  });

  renderBody(await res.text());
  modalTitle.textContent = title;

  modalSubmitBtn.textContent = options.submitLabel ?? "Save";
  modalSubmitBtn.className = `btn ${options.submitClass ?? "btn-primary"}`;

  if (options.showCancel) {
    modalCancelBtn.classList.remove("d-none");
  } else {
    modalCancelBtn.classList.add("d-none");
  }

  modal.show();

  modalSubmitBtn.onclick = () => submitForm(url);
};
