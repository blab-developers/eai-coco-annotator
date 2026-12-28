<script>
import button from "@/mixins/toolBar/button";

import { mapActions, mapState } from "pinia";
import { useEditorStore } from "@/stores/editor";

export default {
  name: "UndoButton",
  mixins: [button],
  data() {
    return {
      icon: "fa-rotate-left",
      disabled: true
    };
  },
  methods: {
    ...mapActions(useEditorStore, ["undo"]),
    execute() {
      this.undo();
    }
  },
  computed: {
    ...mapState(useEditorStore, { undoList: "undos" }),
    name() {
      let length = this.undoList.length;
      if (length == 0) {
        return "Nothing to undo";
      }

      let last = this.undoList[length - 1];
      return "Undo (Last Action: " + last.name + " " + last.action + ")";
    }
  },
  watch: {
    undoList: {
      deep: true,
      handler() {
        this.disabled = this.undoList.length === 0;
        this.iconColor = this.disabled
          ? this.color.disabled
          : this.color.enabled;
      }
    }
  },
  created() {
    this.iconColor = this.color.disabled;
  }
};
</script>
