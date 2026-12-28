<template>
  <nav
    class="navbar navbar-expand-lg fixed-top flex-wrap px-2"
    data-bs-theme="dark"
  >
    <div class="container-fluid px-0">
      <i
        class="fa-solid fa-circle"
        :style="{ color: color }"
        style="padding: 0 10px; font-size: 10px"
        v-tooltip="backendStatus"
      ></i>

      <RouterLink class="navbar-brand" to="/">
        <strong>{{ name }}</strong>
        <span class="subscript">{{ version }}</span>
      </RouterLink>

      <button
        class="navbar-toggler"
        type="button"
        data-bs-toggle="collapse"
        data-bs-target="#navbarSupportedContent"
        aria-controls="navbarSupportedContent"
        aria-expanded="false"
        aria-label="Toggle navigation"
      >
        <span class="navbar-toggler-icon" />
      </button>

      <div class="collapse navbar-collapse" id="navbarSupportedContent">
        <ul class="navbar-nav me-auto">
          <li
            class="nav-item"
            :class="{
              active: $route.name === 'datasets' || $route.name === 'dataset'
            }"
          >
            <RouterLink class="nav-link" to="/datasets">Datasets</RouterLink>
          </li>
          <li
            class="nav-item"
            v-show="$route.name === 'annotate'"
            :class="{ active: $route.name === 'annotate' }"
          >
            <RouterLink class="nav-link" :to="`/dataset/${dataset.id}`">
              {{ dataset.name }}
            </RouterLink>
          </li>
          <li
            class="nav-item"
            :class="{ active: $route.name === 'categories' }"
          >
            <RouterLink class="nav-link" to="/categories"
              >Categories</RouterLink
            >
          </li>
          <li class="nav-item" :class="{ active: $route.name === 'undo' }">
            <RouterLink class="nav-link" to="/undo">Undo</RouterLink>
          </li>
          <li class="nav-item" :class="{ active: $route.name === 'tasks' }">
            <RouterLink class="nav-link" to="/tasks">Tasks</RouterLink>
          </li>
          <li
            v-show="isAdmin"
            class="nav-item"
            :class="{ active: $route.name === 'admin' }"
          >
            <RouterLink class="nav-link d-none d-xl-block" to="/admin/panel"
              >Admin</RouterLink
            >
          </li>
          <li class="nav-item d-none d-xl-block">
            <a class="nav-link" href="/api">API</a>
          </li>
          <li class="nav-item d-none d-xl-block">
            <a
              class="nav-link"
              href="https://github.com/blab-developers/eai-coco-annotator"
              >Help</a
            >
          </li>
        </ul>
        <Status class="nav-link left" />
        <User class="nav-link left" v-if="loginEnabled" />
      </div>
    </div>
  </nav>
</template>

<script>
import { mapState } from "pinia";
import User from "@/components/User.vue";
import { useEditorStore } from "@/stores/editor";
import { useInfoStore } from "@/stores/info";
import { useUserStore } from "@/stores/user";
import Status from "@/components/Status.vue";

export default {
  name: "NavBar",
  components: { Status, User },
  data() {
    return {
      color: "white",
      backendStatus: "Connection unknown"
    };
  },
  computed: {
    ...mapState(useInfoStore, ["version", "loginEnabled", "name", "connected"]),
    ...mapState(useUserStore, ["isAdmin"]),
    ...mapState(useEditorStore, { currentDataset: "dataset" }),
    dataset() {
      let dataset = this.currentDataset;
      if (dataset == null) return { name: "", id: "" };

      return dataset;
    }
  },
  watch: {
    connected(connected) {
      if (connected == null) {
        this.color = "white";
        this.backendStatus = "Connection unknown";
        return;
      }

      if (connected) {
        this.color = "green";
        this.backendStatus = "Connected to backend";
      } else {
        this.color = "red";
        this.backendStatus = "Could not connect to backend";
      }
    }
  }
};
</script>

<style scoped>
.subscript {
  padding: 10px;
  font-size: 10px;
  color: lightgray;
}

.navbar {
  background-color: #383c4a;
}

.left {
  padding: 0;
}
</style>
