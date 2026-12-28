import { io } from "socket.io-client";

// WebSocket only: long-polling needs sticky sessions, and the server runs several
// gunicorn workers behind one address.
export const socket = io({ transports: ["websocket"] });

/** Adds the given event handlers and returns a function that removes them. */
export function subscribe(handlers) {
  const entries = Object.entries(handlers);
  entries.forEach(([event, handler]) => socket.on(event, handler));
  return () =>
    entries.forEach(([event, handler]) => socket.off(event, handler));
}
