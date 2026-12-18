// The person's name for this browser session (BR5.1, S2.7). Kept only in sessionStorage, under
// one key; this module is the only place that reads or writes it.

const KEY = "roombooker.name";

export const NAME_MAX_LENGTH = 100;

export function loadName() {
  return sessionStorage.getItem(KEY) ?? "";
}

export function saveName(name) {
  const trimmed = name.trim();
  sessionStorage.setItem(KEY, trimmed);
  return trimmed;
}
