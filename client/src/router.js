import { createRouter, createWebHashHistory } from "vue-router";

import About from "@/views/About.vue";
import AdminPanel from "@/views/AdminPanel.vue";
import Annotator from "@/views/Annotator.vue";
import Auth from "@/views/Auth.vue";
import Categories from "@/views/Categories.vue";
import Dataset from "@/views/Dataset.vue";
import Datasets from "@/views/Datasets.vue";
import PageNotFound from "@/views/PageNotFound.vue";
import Tasks from "@/views/Tasks.vue";
import Undo from "@/views/Undo.vue";
import User from "@/views/User.vue";

export const routes = [
  { path: "/about", name: "about", component: About },
  { path: "/datasets", alias: "/", name: "datasets", component: Datasets },
  { path: "/categories", name: "categories", component: Categories },
  { path: "/undo", name: "undo", component: Undo },
  {
    path: "/annotate/:identifier",
    name: "annotate",
    component: Annotator,
    props: true
  },
  {
    path: "/dataset/:identifier",
    name: "dataset",
    component: Dataset,
    props: true
  },
  { path: "/auth", name: "authentication", component: Auth, props: true },
  { path: "/user", name: "user", component: User },
  { path: "/admin/panel", name: "admin", component: AdminPanel },
  { path: "/tasks", name: "tasks", component: Tasks },
  { path: "/:pathMatch(.*)*", name: "not-found", component: PageNotFound }
];

export default createRouter({ history: createWebHashHistory(), routes });
