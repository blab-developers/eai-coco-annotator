import axios from "axios";
import { defineStore } from "pinia";

export const useUserStore = defineStore("user", {
  state: () => ({
    isAuthenticated: false,
    isAuthenticatePending: true,
    isLogoutPending: false,
    error: null,
    user: null
  }),
  getters: {
    isAdmin: (state) => (state.user ? state.user.is_admin : false),
    loginEnabled: (state) => {
      if (!state.user) return false;
      if (!state.user.anonymous) return true;
      return state.user.anonymous;
    }
  },
  actions: {
    setUserInfo() {
      this.isAuthenticatePending = true;
      return axios
        .get("/api/user/")
        .then((response) => {
          this.user = response.data.user;
          this.isAuthenticated = true;
        })
        .catch(() => {
          this.isAuthenticated = false;
        })
        .finally(() => (this.isAuthenticatePending = false));
    },
    register(payload) {
      return this.authenticate("/api/user/register", payload);
    },
    login(payload) {
      return this.authenticate("/api/user/login", payload);
    },
    async authenticate(url, { user, successCallback, errorCallback }) {
      if (this.isAuthenticated) return false;

      this.error = null;
      this.isAuthenticatePending = true;

      return axios
        .post(url, { ...user })
        .then((response) => {
          this.user = response.data.user;
          this.isAuthenticatePending = false;
          this.isAuthenticated = true;
          if (successCallback != null) successCallback(response);
          return true;
        })
        .catch((error) => {
          this.fail(error);
          if (errorCallback != null) errorCallback(error);
          return false;
        });
    },
    fail(error) {
      this.error = error;
      this.isAuthenticatePending = false;
      this.isLogoutPending = false;
    },
    async logout() {
      if (!this.isAuthenticated) return false;

      this.isLogoutPending = true;
      this.error = null;

      return axios
        .get("/api/user/logout")
        .then(() => {
          this.user = null;
          this.isAuthenticated = false;
          this.isLogoutPending = false;
          return true;
        })
        .catch((error) => {
          this.fail(error);
          return false;
        });
    }
  }
});
