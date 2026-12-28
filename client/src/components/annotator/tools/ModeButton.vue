<script>
import button from "@/mixins/toolBar/button";

export default {
  name: "ModeButton",
  mixins: [button],
  props: {
    modelValue: {
      type: String,
      required: true
    }
  },
  emits: ["update:modelValue"],
  data() {
    return {
      name: "Mode: " + this.modelValue
    };
  },
  watch: {
    modelValue() {
      this.name = "Mode: " + this.modelValue;
    }
  },
  computed: {
    icon() {
      if (this.modelValue == "segment") return "fa-pen-to-square";
      if (this.modelValue == "label") return "fa-tags";
      return "";
    }
  },
  methods: {
    next() {
      if (this.modelValue == "segment") return "label";
      return "segment";
    },
    execute() {
      this.$emit("update:modelValue", this.next());
    }
  }
};
</script>
