import axios from "axios";
import { defineStore } from "pinia";

export const useInfoStore = defineStore("info", {
  state: () => ({
    loading: true,
    allowRegistration: true,
    loginEnabled: true,
    version: "loading",
    totalUsers: 1,
    name: "COCO Annotator",
    connected: null
  }),
  actions: {
    setConnected(connected) {
      this.connected = connected;
    },
    increamentUserCount() {
      this.totalUsers++;
    },
    getServerInfo() {
      this.loading = true;
      return axios
        .get("/api/info/")
        .then((response) => {
          const data = response.data;
          this.version = data.git.tag;
          this.allowRegistration = data.allow_registration;
          this.loginEnabled = data.login_enabled;
          this.totalUsers = data.total_users;
        })
        .catch(() => {
          this.version = "unknown";
        })
        .finally(() => (this.loading = false));
    }
  }
});
