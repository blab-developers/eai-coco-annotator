// jsdom has no canvas. paper.js only needs a 2D context that accepts every call.
const context = (canvas) =>
  new Proxy(
    { canvas },
    {
      get(target, key) {
        if (key in target) return target[key];
        if (key === "getImageData" || key === "createImageData") {
          return (x, y, width = 1, height = 1) => ({
            data: new Uint8ClampedArray(width * height * 4),
            width,
            height
          });
        }
        if (key === "measureText") return () => ({ width: 0 });
        return () => {};
      },
      set(target, key, value) {
        target[key] = value;
        return true;
      }
    }
  );

HTMLCanvasElement.prototype.getContext = function () {
  return context(this);
};
Element.prototype.scrollIntoView = () => {};
