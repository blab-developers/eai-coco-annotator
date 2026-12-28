<template>
  <div id="app">
    <NavBar v-show="showNavBar" />
    <RouterView :key="$route.fullPath" />
  </div>
</template>

<script>
import { mapActions, mapState } from "pinia";
import NavBar from "@/components/NavBar.vue";
import { socket, subscribe } from "@/socket";
import { useInfoStore } from "@/stores/info";
import { useUserStore } from "@/stores/user";
import { showToast } from "@/toast";

export default {
  name: "App",
  components: { NavBar },
  methods: {
    ...mapActions(useUserStore, ["setUserInfo"]),
    ...mapActions(useInfoStore, ["getServerInfo", "setConnected"]),
    toAuthPage() {
      this.$router.push({
        name: "authentication"
      });
    }
  },
  data() {
    return { loader: null };
  },
  computed: {
    showNavBar() {
      let notShow = ["authentication", "setup"];
      return notShow.indexOf(this.$route.name) === -1;
    },
    ...mapState(useUserStore, ["isAuthenticated", "isAuthenticatePending"]),
    ...mapState(useInfoStore, ["loading", "connected"]),
    loginRequired() {
      if (this.isAuthenticatePending) {
        return false;
      }
      return !this.isAuthenticated;
    }
  },
  watch: {
    loading() {
      if (!this.loading && this.loader != null) {
        this.loader.hide();
      }
    },
    connected() {
      if (this.connected) return;

      setTimeout(() => {
        if (this.connected) return;
        showToast(
          "warning",
          "Connection Lost",
          "Connection lost to the backend"
        );
      }, 1000);
    },
    loginRequired: {
      handler(newValue) {
        if (newValue) {
          this.toAuthPage();
        } else {
          if (this.$router.name == "authentication") {
            this.$router.push({
              name: "datasets"
            });
          }
        }
      },
      immediate: true
    }
  },
  mounted() {
    if (this.$route.name.toLowerCase() !== "annotate") {
      this.loader = this.$loading.show({
        height: 100
      });
    }
  },
  unmounted() {
    this.unsubscribe();
  },
  created() {
    this.unsubscribe = subscribe({
      connect: () => this.setConnected(true),
      disconnect: () => this.setConnected(false)
    });
    if (socket.connected) this.setConnected(true);
    this.setUserInfo();
    this.getServerInfo();
  }
};
</script>

<style>
@import "./assets/tagsStyle.css";

a,
.btn-link {
  text-decoration: none;
}

#app {
  font-family: "Avenir", Helvetica, Arial, sans-serif;
  -webkit-font-smoothing: antialiased;
  -moz-osx-font-smoothing: grayscale;
  text-align: center;
  color: #2c3e50;
  height: inherit;
  width: inherit;
  overflow: hidden;
}
</style>
