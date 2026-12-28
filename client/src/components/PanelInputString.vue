<template>
  <div class="input-group tool-input-group">
    <span class="input-group-text tool-option-font">{{ name }}</span>
    <input
      v-model="localValue"
      class="form-control tool-option-input"
      @keyup.enter="$emit('submit')"
    />
  </div>
</template>

<script>
export default {
  name: "PanelInputString",
  emits: ["update:modelValue", "submit"],
  props: {
    name: {
      type: String,
      required: true
    },
    modelValue: {
      type: String,
      required: true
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
  font-size: 12px;
  height: 20px;
}
</style>
