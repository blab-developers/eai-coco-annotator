<template>
  <div class="input-group tool-input-group">
    <span class="input-group-text tool-option-font">{{ name }}</span>
    <input
      v-model.number="localValue"
      type="number"
      :min="min"
      :max="max"
      :step="step"
      class="form-control tool-option-input"
    />
  </div>
</template>

<script>
export default {
  name: "PanelInputNumber",
  emits: ["update:modelValue"],
  props: {
    name: {
      type: String,
      required: true
    },
    modelValue: {
      type: Number,
      required: true
    },
    max: {
      type: String,
      default: "10"
    },
    min: {
      type: String,
      default: "1"
    },
    step: {
      type: String,
      default: "1"
    }
  },
  data() {
    return {
      localValue: this.modelValue
    };
  },
  watch: {
    localValue() {
      this.$emit("update:modelValue", this.localValue);
    },
    modelValue(newValue) {
      this.localValue = newValue;
    }
  }
};
</script>

<style scoped>
.tool-input-group {
  padding-top: 3px;
}

.tool-option-font {
  border-color: #4b5162;
  background-color: #383c4a;
  color: white;
  font-size: 12px;
  height: 20px;
}

.tool-option-input {
  display: table-cell;
  border-color: #4b5162;
  color: white;
  padding: 0 0 0 3px;
  background-color: #383c4a;
  height: 20px;
  font-size: 12px;
}
</style>
