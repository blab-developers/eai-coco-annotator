<template>
  <div
    class="d-flex align-items-center my-2 my-lg-0"
    style="margin-right: 10px"
  >
    <div
      class="my-sm-0 btn-sm disabled"
      :class="buttonType"
      style="border: none"
    >
      <i
        v-if="allLoaded"
        class="fa-solid fa-check status-icon"
        style="float: left"
      >
      </i>
      <i v-else class="fa-solid fa-spinner fa-spin-pulse fa-fw status-icon"></i>
      {{ message }}
    </div>
  </div>
</template>

<script>
import { mapState } from "pinia";
import { useEditorStore } from "@/stores/editor";

export default {
  name: "Status",
  data() {
    return {
      lastProcess: ""
    };
  },
  computed: {
    buttonType() {
      if (this.allLoaded) {
        return "btn-outline-success";
      }
      return "btn-outline-danger";
    },
    ...mapState(useEditorStore, { process: "processes" }),
    message() {
      if (this.process.length > 1) {
        return "Multiple tasks running ...";
      }
      if (this.process.length === 1) {
        return this.process[0];
      }

      if (this.lastProcess === "") {
        return "Done";
      }

      return (
        "Done " +
        this.lastProcess.charAt(0).toLowerCase() +
        this.lastProcess.slice(1)
      );
    },
    allLoaded() {
      return this.process.length === 0;
    }
  },
  watch: {
    process: {
      deep: true,
      handler() {
        if (this.process.length === 1) {
          this.lastProcess = this.process[0];
        }
      }
    }
  }
};
</script>

<style scoped>
.status-icon {
  margin: 3px 5px 0 0;
  float: left;
}
</style>
