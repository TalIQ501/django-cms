import { getUiState, updateUiState } from "./storage.js";
import { DEFAULT_UI_STATE } from "./defaults.js"


const applySidebar = (state) => {
  const sidebar = document.getElementById("sidebar");
  const content = document.getElementById("content");

  if (!sidebar || !content) return;

  if (state === "hidden") {
    sidebar.classList.add("hidden");
    content.classList.add("full");
  } else {
    sidebar.classList.remove("hidden");
    content.classList.remove("full");
  }
};

const initSidebar = () => {
  const state = getUiState();
  applySidebar(state.sidebar);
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
