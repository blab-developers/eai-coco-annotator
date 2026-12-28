import { flushPromises, mount } from "@vue/test-utils";
import { describe, expect, it } from "vitest";

import TagsInput from "@/components/TagsInput.vue";
import { showToast } from "@/toast";

describe("TagsInput", () => {
  it("shows tag text literally and reports changes", async () => {
    let wrapper = null;
    wrapper = mount(TagsInput, {
      props: {
        elementId: "tags",
        modelValue: ["<img src=x>"],
        "onUpdate:modelValue": (value) =>
          wrapper?.setProps({ modelValue: value })
      }
    });
    expect(wrapper.find("img").exists()).toBe(false);

    const input = wrapper.find('input[type="text"]');
    await input.setValue("dog");
    await input.trigger("keydown.enter");
    await flushPromises();
    expect(wrapper.props("modelValue")).toEqual(["<img src=x>", "dog"]);

    await input.trigger("keydown", { key: "Delete" });
    expect(wrapper.props("modelValue")).toHaveLength(2);
    await input.trigger("keydown", { key: "Backspace" });
    await flushPromises();
    expect(wrapper.props("modelValue")).toEqual(["<img src=x>"]);
  });
});

describe("showToast", () => {
  it("inserts server messages as text", () => {
    showToast("danger", "Error", "<img src=x>");
    const toast = document.querySelector("#toasts .toast");
    expect(toast.querySelector("img")).toBeNull();
    expect(toast.textContent).toContain("<img src=x>");
  });
});
