<template>
  <div class="input-group tool-input-group">
    <span class="input-group-text tool-option-font">{{ name }}</span>
    <select v-model="localValue" class="form-select tool-option-input">
      <option
        :key="option.key"
        v-for="option in options"
        :value="option.key"
        :selected="option.selected"
      >
        {{ option.value }}
      </option>
    </select>
  </div>
</template>

<script>
export default {
  name: "PanelInputDropdown",
  emits: ["update:modelValue"],
  props: {
    name: {
      type: String,
      required: true
    },
    modelValue: {
      type: [Number, Array, Object, String],
      required: true
    },
    values: {
      type: Object,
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
  },
  computed: {
    options() {
      let array = [];
      Object.keys(this.values).forEach((k) => {
        array.push({
          key: k,
          value: this.values[k],
          selected: this.modelValue == k
        });
      });
      return array;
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
