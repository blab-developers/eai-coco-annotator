import "@fortawesome/fontawesome-free/css/fontawesome.min.css";
import "@fortawesome/fontawesome-free/css/regular.min.css";
import "@fortawesome/fontawesome-free/css/solid.min.css";
import "bootstrap/dist/css/bootstrap.min.css";
import "vue-loading-overlay/dist/css/index.css";
// Registers Bootstrap's data-bs-* behaviour (modals, dropdowns, tabs, collapse).
import "bootstrap";

import { createPinia } from "pinia";
import { createApp } from "vue";
import { LoadingPlugin } from "vue-loading-overlay";

import App from "@/App.vue";
import { vPinch } from "@/directives/pinch";
import { vTooltip } from "@/directives/tooltip";
import router from "@/router";

const app = createApp(App);

app.use(createPinia());
app.use(router);
app.use(LoadingPlugin);
app.directive("tooltip", vTooltip);
app.directive("pinch", vPinch);

router.isReady().then(() => app.mount("#app"));
