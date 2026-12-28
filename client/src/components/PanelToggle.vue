<template>
  <button
    class="btn btn-outline-light tool-input-button"
    :class="{ active: modelValue }"
    @click="$emit('update:modelValue', !modelValue)"
  >
    {{ name }}
  </button>
</template>

<script>
export default {
  name: "ToggleButton",
  emits: ["update:modelValue"],
  props: {
    name: {
      type: String,
      required: true
    },
    modelValue: {
      type: Boolean,
      required: true
    }
  }
};
</script>

<style scoped>
.tool-input-button {
  height: 20px;
  border-color: #4b5162;
  padding: 0 0 0 11px;
  font-size: 12px;
  width: 100%;
}

.tool-input-button:hover {
  background-color: transparent;
  color: white;
}
</style>
