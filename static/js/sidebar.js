import { getUiState, updateUiState } from "./storage.js";
import { DEFAULT_UI_STATE } from "./defaults.js";

const applySidebar = (state, animate = true) => {
  const sidebar = document.getElementById("sidebar");
  const content = document.getElementById("content");

  if (!sidebar || !content) return;

  if (!animate) {
    sidebar.classList.add("no-transition");
    content.classList.add("no-transition");
  }

  if (state === "hidden") {
    sidebar.classList.add("hidden");
    content.classList.add("full");
  } else {
    sidebar.classList.remove("hidden");
    content.classList.remove("full");
  }

  if (!animate) {
    sidebar.offsetHeight;
    sidebar.classList.remove("no-transition");
    content.classList.remove("no-transition");
  }
};

const initSidebar = () => {
  const state = getUiState();
  applySidebar(state.sidebar, false);
};

const toggleSidebar = () => {
  if (!window.IS_AUTHENTICATED) return;

  const newState = updateUiState((state) => {
    const current = state.sidebar ?? DEFAULT_UI_STATE.sidebar;

    return {
      ...state,
      sidebar: current === "hidden" ? "visible" : "hidden",
    };
  });

  applySidebar(newState.sidebar);
};

document.addEventListener("DOMContentLoaded", () => {
  initSidebar();

  const btn = document.getElementById("btn-toggle-sidebar");

  btn?.addEventListener("click", toggleSidebar);
});
