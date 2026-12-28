import { flushPromises, mount } from "@vue/test-utils";
import axios from "axios";
import { createPinia } from "pinia";
import { afterEach, beforeEach, describe, expect, it, vi } from "vitest";
import { LoadingPlugin } from "vue-loading-overlay";
import { createMemoryHistory, createRouter } from "vue-router";

import App from "@/App.vue";
import { vPinch } from "@/directives/pinch";
import { vTooltip } from "@/directives/tooltip";
import paper from "@/paper";
import { routes } from "@/router";
import { useEditorStore } from "@/stores/editor";

const socket = vi.hoisted(() => {
  const handlers = new Map();
  return {
    handlers,
    emitted: [],
    connected: true,
    receive(event, data) {
      [...(handlers.get(event) ?? [])].forEach((handler) => handler(data));
    }
  };
});

vi.mock("@/socket", () => ({
  socket: {
    connected: socket.connected,
    emit: (...args) => socket.emitted.push(args)
  },
  subscribe(events) {
    for (const [event, handler] of Object.entries(events)) {
      if (!socket.handlers.has(event)) socket.handlers.set(event, new Set());
      socket.handlers.get(event).add(handler);
    }
    return () => {
      for (const [event, handler] of Object.entries(events)) {
        socket.handlers.get(event).delete(handler);
      }
    };
  }
}));

// paper.js loads rasters through the browser's image decoder, which jsdom lacks.
class FakeRaster {
  constructor() {
    this.width = 200;
    this.height = 100;
    this.image = document.createElement("canvas");
    this.canvas = this.image;
    setTimeout(() => this.onLoad?.());
  }
  sendToBack() {}
  getAverageColor() {
    return null;
  }
}

const category = {
  id: 3,
  name: "cat",
  supercategory: "animal",
  color: "#ff0000",
  creator: "admin",
  numberAnnotations: 1,
  keypoint_labels: ["nose", "tail"],
  keypoint_edges: [[1, 2]],
  keypoint_colors: ["#00ff00", "#0000ff"]
};
const annotation = (id) => ({
  id,
  category_id: 3,
  image_id: 5,
  color: "#00ff00",
  metadata: { name: `a${id}` },
  width: 200,
  height: 100,
  segmentation: [[10, 10, 60, 10, 60, 60]],
  keypoints: [20, 20, 2, 40, 40, 2],
  isbbox: false
});
const dataset = {
  id: 1,
  name: "pets",
  categories: [3],
  users: ["admin"],
  owner: "admin",
  numberImages: 1,
  numberAnnotated: 0,
  first_image_id: 5,
  default_annotation_metadata: {},
  permissions: { owner: true, download: true, delete: true }
};
const image = {
  id: 5,
  file_name: "a.png",
  annotating: [],
  num_annotations: 2,
  annotated: true
};
const user = { username: "admin", name: "Admin", is_admin: true };

function respond(url) {
  if (url.startsWith("/api/info")) {
    return {
      git: { tag: "test" },
      allow_registration: true,
      login_enabled: true,
      total_users: 1
    };
  }
  if (url === "/api/user/") return { user };
  if (url.startsWith("/api/annotator/data/")) {
    return {
      image: { ...image, previous: null, next: 6, category_ids: [3] },
      dataset: { ...dataset, annotate_url: "" },
      categories: [
        { ...category, annotations: [annotation(11), annotation(12)] }
      ],
      preferences: {}
    };
  }
  if (url.startsWith("/api/dataset/data")) {
    return {
      datasets: [dataset],
      categories: [category],
      subdirectories: [],
      pagination: { pages: 1, page: 1 }
    };
  }
  if (url.startsWith("/api/dataset/1/data")) {
    return {
      images: [image],
      dataset,
      categories: [category],
      total: 1,
      pages: 1,
      subdirectories: ["sub"]
    };
  }
  if (url.startsWith("/api/category/data")) {
    return {
      categories: [category],
      pagination: { page: 1, pages: 1, total: 1 }
    };
  }
  if (url.startsWith("/api/admin/users")) return { users: [user], total: 1 };
  if (url.startsWith("/api/undo/")) {
    return [{ id: 1, instance: "dataset", name: "old", ago: "1 day" }];
  }
  if (url.startsWith("/api/tasks")) {
    return [{ id: 7, name: "scan", group: "Scan", progress: 100 }];
  }
  return {};
}

let wrapper;
let pinia;
const problems = [];

async function open(path) {
  const router = createRouter({ history: createMemoryHistory(), routes });
  router.push(path);
  await router.isReady();
  pinia = createPinia();
  wrapper = mount(App, {
    attachTo: document.body,
    global: {
      plugins: [pinia, router, LoadingPlugin],
      directives: { tooltip: vTooltip, pinch: vPinch },
      config: {
        warnHandler: (message) => problems.push(message),
        errorHandler: (error) => problems.push(error.stack)
      }
    }
  });
  await settle();
  return router;
}

async function settle() {
  for (let i = 0; i < 3; i++) {
    await flushPromises();
    await new Promise((resolve) => setTimeout(resolve, 5));
  }
}

beforeEach(() => {
  problems.length = 0;
  socket.emitted.length = 0;
  socket.handlers.clear();
  localStorage.clear();
  vi.spyOn(paper, "Raster").mockImplementation(function () {
    return new FakeRaster();
  });
  vi.spyOn(axios, "get").mockImplementation(async (url) => ({
    data: respond(url)
  }));
  for (const method of ["post", "put", "delete"]) {
    vi.spyOn(axios, method).mockResolvedValue({ data: {} });
  }
});

afterEach(() => {
  wrapper.unmount();
  document.body.innerHTML = "";
  vi.restoreAllMocks();
});

describe("every route mounts without warnings or errors", () => {
  it.each([
    ["/datasets", "pets"],
    ["/dataset/1", "a.png"],
    ["/categories", "cat"],
    ["/undo", "old"],
    ["/tasks", "scan"],
    ["/user", "Change Password"],
    ["/admin/panel", "Create User"],
    ["/about", "Annotaiton"],
    ["/nowhere", "404"],
    ["/annotate/5", "cat (2)"]
  ])("%s", async (path, text) => {
    await open(path);
    expect(wrapper.text()).toContain(text);
    expect(problems).toEqual([]);
  });
});

it("shows the login form to a signed-out visitor", async () => {
  axios.get.mockImplementation(async (url) => {
    if (url === "/api/user/") throw new Error("401");
    return { data: respond(url) };
  });
  const router = await open("/datasets");
  expect(router.currentRoute.value.name).toBe("authentication");
  expect(wrapper.text()).toContain("Login");
});

describe("annotator", () => {
  const view = () => wrapper.findComponent({ name: "Annotator" }).vm;
  const categoryView = () => wrapper.findComponent({ name: "Category" }).vm;

  it("draws annotations and switches tools", async () => {
    await open("/annotate/5");
    const cat = categoryView();
    const first = cat.getAnnotation(0);
    expect(first.compoundPath.children).toHaveLength(1);
    expect(first.keypoints._keypoints).toHaveLength(2);

    cat.onClick();
    cat.onAnnotationClick(0);
    await settle();
    expect(view().currentAnnotation.annotation.id).toBe(11);

    for (const name of [
      "BBox",
      "Polygon",
      "Magic Wand",
      "Brush",
      "Eraser",
      "Keypoints",
      "Select"
    ]) {
      view().activeTool = name;
      await settle();
    }
    expect(problems).toEqual([]);
  });

  it("edits, undoes, saves and deletes", async () => {
    await open("/annotate/5");
    const cat = categoryView();
    cat.onClick();
    cat.onAnnotationClick(0);
    await settle();

    const first = view().currentAnnotation;
    const before = first.compoundPath.area;
    first.unite(new paper.Path.Rectangle([-90, -40], [40, 40]));
    expect(Math.abs(first.compoundPath.area)).toBeGreaterThan(Math.abs(before));
    useEditorStore(pinia).undo();
    expect(first.compoundPath.area).toBeCloseTo(before);

    first.deleteKeypoint(first.keypoints._labelled[1]);
    await settle();
    expect(first.keypointListView[0].visibility).toBe(0);

    view().save();
    await settle();
    const [url, body] = axios.post.mock.calls.at(-1);
    expect(url).toBe("/api/annotator/data");
    expect(JSON.parse(body).categories[0].annotations).toHaveLength(2);

    first.deleteAnnotation();
    await settle();
    expect(cat.category.annotations.map((a) => a.id)).toEqual([12]);
    expect(socket.emitted.at(-1)[0]).toBe("annotation");
    expect(problems).toEqual([]);
  });

  it("handles keyboard shortcuts", async () => {
    await open("/annotate/5");
    const press = (key) => {
      document.body.dispatchEvent(
        new KeyboardEvent("keydown", { key, bubbles: true })
      );
      document.body.dispatchEvent(
        new KeyboardEvent("keyup", { key, bubbles: true })
      );
    };
    categoryView().onClick();
    categoryView().onAnnotationClick(0);
    await settle();
    press("v");
    await settle();
    expect(view().activeTool).toBe("Polygon");
    press("s");
    await settle();
    expect(view().activeTool).toBe("Select");
    expect(problems).toEqual([]);
  });

  it("applies socket events and saves before leaving", async () => {
    const router = await open("/annotate/5");
    socket.receive("annotating", {
      image_id: 5,
      active: true,
      username: "bo"
    });
    socket.receive("annotation", {
      action: "create",
      annotation: annotation(13)
    });
    await settle();
    expect(wrapper.text()).toContain("being annotated by bo");
    expect(categoryView().category.annotations).toHaveLength(3);

    await router.push("/datasets");
    await settle();
    expect(axios.post.mock.calls.at(-1)[0]).toBe("/api/annotator/data");
    expect(socket.handlers.get("annotating").size).toBe(0);
    expect(socket.handlers.get("annotation").size).toBe(0);
    expect(problems).toEqual([]);
  });
});
