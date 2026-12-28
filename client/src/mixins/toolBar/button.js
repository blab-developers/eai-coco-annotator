import { h, resolveDirective, withDirectives } from "vue";

/** A left toolbar icon which runs execute() on click. */
export default {
  data() {
    return {
      color: {
        enabled: "white",
        active: "#2ecc71",
        disabled: "gray"
      },
      iconColor: "",
      delay: 400
    };
  },
  methods: {
    click() {
      if (!this.disabled) {
        this.toggleAnimation();
        this.execute();
      }
    },
    toggleAnimation() {
      this.iconColor = this.color.active;
      setTimeout(() => {
        this.iconColor = this.color.enabled;
      }, this.delay);
    }
  },
  created() {
    this.iconColor = this.color.enabled;
  },
  render() {
    const icon = h("i", {
      class: ["fa-solid", this.icon],
      style: { color: this.iconColor },
      onClick: this.click
    });
    return h("div", [
      withDirectives(icon, [
        [resolveDirective("tooltip"), this.name, "", { right: true }]
      ]),
      h("br")
    ]);
  }
};
