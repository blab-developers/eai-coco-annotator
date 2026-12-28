import { Toast } from "bootstrap";

const CONTAINER_ID = "toasts";

function container() {
  let element = document.getElementById(CONTAINER_ID);
  if (element) return element;

  element = document.createElement("div");
  element.id = CONTAINER_ID;
  element.className = "toast-container position-fixed bottom-0 start-0 p-3";
  document.body.appendChild(element);
  return element;
}

/**
 * Shows a notification. Title and message are inserted as text, never as HTML.
 * @param {"success"|"danger"|"warning"} type
 */
export function showToast(type, title, message) {
  const toast = document.createElement("div");
  toast.className = `toast text-bg-${type}`;
  toast.setAttribute("role", "alert");

  const body = document.createElement("div");
  body.className = "toast-body text-start";
  const heading = document.createElement("strong");
  heading.className = "d-block";
  heading.textContent = title;
  const text = document.createElement("span");
  text.textContent = message;
  body.append(heading, text);
  toast.appendChild(body);

  container().appendChild(toast);
  toast.addEventListener("hidden.bs.toast", () => toast.remove());
  new Toast(toast, { delay: 5000 }).show();
}
