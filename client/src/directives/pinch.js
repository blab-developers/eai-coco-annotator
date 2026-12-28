/**
 * Two-finger pinch on an element. The value is { start(event), move(event) };
 * move receives { center: { x, y }, scale } with the center relative to the
 * element and the scale relative to the distance when the pinch began.
 */
const listeners = new WeakMap();

const distance = ([a, b]) => Math.hypot(a.x - b.x, a.y - b.y);

export const vPinch = {
  mounted(element, binding) {
    const pointers = new Map();
    let startDistance = 0;
    let handlers = binding.value;

    const down = (event) => {
      if (event.pointerType !== "touch") return;
      pointers.set(event.pointerId, { x: event.clientX, y: event.clientY });
      if (pointers.size !== 2) return;
      startDistance = distance([...pointers.values()]);
      handlers.start(event);
    };
    const move = (event) => {
      if (!pointers.has(event.pointerId)) return;
      pointers.set(event.pointerId, { x: event.clientX, y: event.clientY });
      if (pointers.size !== 2 || startDistance === 0) return;

      const points = [...pointers.values()];
      const bounds = element.getBoundingClientRect();
      event.preventDefault();
      handlers.move({
        center: {
          x: (points[0].x + points[1].x) / 2 - bounds.left,
          y: (points[0].y + points[1].y) / 2 - bounds.top
        },
        scale: distance(points) / startDistance
      });
    };
    const up = (event) => pointers.delete(event.pointerId);

    const events = {
      pointerdown: down,
      pointermove: move,
      pointerup: up,
      pointercancel: up
    };
    element.style.touchAction = "none";
    Object.entries(events).forEach(([name, handler]) =>
      element.addEventListener(name, handler)
    );
    listeners.set(element, {
      events,
      update: (value) => (handlers = value)
    });
  },
  updated(element, binding) {
    listeners.get(element).update(binding.value);
  },
  unmounted(element) {
    Object.entries(listeners.get(element).events).forEach(([name, handler]) =>
      element.removeEventListener(name, handler)
    );
    listeners.delete(element);
  }
};
