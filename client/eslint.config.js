import js from "@eslint/js";
import prettier from "eslint-config-prettier";
import vue from "eslint-plugin-vue";
import globals from "globals";

export default [
  { ignores: ["dist/", "src/components/annotator/tools/magic-wand.js"] },
  js.configs.recommended,
  ...vue.configs["flat/strongly-recommended"],
  {
    languageOptions: {
      ecmaVersion: "latest",
      sourceType: "module",
      globals: { ...globals.browser }
    },
    rules: {
      // Components edit the reactive objects their parents pass down.
      "vue/no-mutating-props": "off",
      "vue/multi-word-component-names": "off",
      "vue/no-reserved-component-names": "off"
    }
  },
  {
    files: ["tests/**", "*.config.js"],
    languageOptions: { globals: { ...globals.node, ...globals.vitest } }
  },
  prettier
];
