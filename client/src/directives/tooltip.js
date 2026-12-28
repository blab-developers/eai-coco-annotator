import { Tooltip } from "bootstrap";

const placement = (binding) => (binding.modifiers.right ? "right" : "top");

export const vTooltip = {
  mounted(element, binding) {
    new Tooltip(element, {
      title: () => element.dataset.tooltip,
      placement: placement(binding),
      trigger: "hover"
    });
    element.dataset.tooltip = binding.value;
  },
  updated(element, binding) {
    element.dataset.tooltip = binding.value;
  },
  beforeUnmount(element) {
    Tooltip.getInstance(element)?.dispose();
  }
};
