import { DEFAULT_UI_STATE } from "./defaults.js";

const STORAGE_KEY = "ui_state";

export const getUiState = () => {
  try {
    const stored = localStorage.getItem(STORAGE_KEY);
    return stored ? JSON.parse(stored) : DEFAULT_UI_STATE;
  } catch {
    return DEFAULT_UI_STATE;
  }
};

export const setUiState = (state) =>
  localStorage.setItem(STORAGE_KEY, JSON.stringify(state));

export const updateUiState = (updater) => {
  const current = getUiState();
  const updated = updater(current);
  setUiState(updated);
  return updated;
};