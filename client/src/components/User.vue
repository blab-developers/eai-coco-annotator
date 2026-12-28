<template>
  <div
    class="d-flex align-items-center my-2 my-lg-0"
    style="margin-right: 10px"
  >
    <div class="dropdown">
      <button
        type="button"
        class="btn btn-outline-light btn-sm dropdown-toggle"
        id="dropdownMenuLink"
        data-bs-toggle="dropdown"
        aria-expanded="false"
      >
        {{ display }}
      </button>

      <ul
        class="dropdown-menu dropdown-menu-end"
        aria-labelledby="dropdownMenuLink"
      >
        <li v-show="isAdmin">
          <RouterLink class="dropdown-item" to="/admin/panel"
            >Admin Panel</RouterLink
          >
        </li>
        <li>
          <RouterLink class="dropdown-item" to="/user"
            >User Settings</RouterLink
          >
        </li>
        <li>
          <button type="button" class="dropdown-item" @click="logoutButton">
            Logout
          </button>
        </li>
      </ul>
    </div>
  </div>
</template>

<script>
import { mapActions, mapState } from "pinia";
import { useUserStore } from "@/stores/user";

export default {
  name: "User",
  methods: {
    ...mapActions(useUserStore, ["logout"]),
    logoutButton() {
      if (this.$route.name === "annotate") {
        this.$router.replace({ name: "datasets" }).then(() => this.logout());
        return;
      }
      this.logout();
    }
  },
  computed: {
    ...mapState(useUserStore, ["user", "isAdmin"]),
    display() {
      if (!this.user) return "";
      return this.user.name.length === 0 ? this.user.username : this.user.name;
    }
  }
};
</script>
