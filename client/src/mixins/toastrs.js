import { showToast } from "@/toast";

export default {
  methods: {
    axiosReqestError(title, message) {
      showToast("danger", title, message);
    },
    axiosReqestSuccess(title, message) {
      showToast("success", title, message);
    }
  }
};
