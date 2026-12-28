import paper from "@/paper";
import { h, resolveDirective, withDirectives } from "vue";

/** A left toolbar icon which activates a paper.js tool, bound with v-model. */
export default {
  props: {
    modelValue: {
      type: String,
      required: true
    }
  },
  emits: ["update:modelValue", "setcursor"],
  data() {
    return {
      tool: null,
      enabled: false,
      cursor: "default",
      color: {
        enabled: "white",
        active: "#2ecc71",
        disabled: "gray",
        toggle: "red"
      }
    };
  },
  methods: {
    onMouseMove() {},
    onMouseDown() {},
    onMouseDrag() {},
    onMouseUp() {},
    click() {
      this.update();
    },
    update() {
      if (this.isDisabled) return;

      this.$emit("update:modelValue", this.name);
    },
    setPreferences() {}
  },
  computed: {
    isActive() {
      return this.modelValue === this.name;
    },
    iconColor() {
      if (this.isDisabled) return this.color.disabled;

      if (this.isToggled) return this.color.toggle;
      if (this.isActive) return this.color.active;

      return this.color.enabled;
    },
    isDisabled() {
      return false;
    },
    isToggled() {
      return false;
    },
    tooltip() {
      if (this.isDisabled) {
        return this.name + " (select an annotation to activate tool)";
      }
      return this.name + " Tool";
    }
  },
  watch: {
    isActive(active) {
      if (active) {
        this.$emit("setcursor", this.cursor);
        this.tool.activate();
      }
    },
    isDisabled(disabled) {
      if (disabled && this.isActive) {
        this.$emit("update:modelValue", "Select");
      }
    }
  },
  mounted() {
    this.tool = new paper.Tool();

    this.tool.onMouseDown = this.onMouseDown;
    this.tool.onMouseDrag = this.onMouseDrag;
    this.tool.onMouseMove = this.onMouseMove;
    this.tool.onMouseUp = this.onMouseUp;
    if (this.isActive) this.$emit("setcursor", this.cursor);
  },
  render() {
    const icon = h("i", {
      class: ["fa-solid", this.icon],
      style: { color: this.iconColor },
      onClick: this.click
    });
    return h("div", [
      withDirectives(icon, [
        [resolveDirective("tooltip"), this.tooltip, "", { right: true }]
      ]),
      h("br")
    ]);
  }
};
