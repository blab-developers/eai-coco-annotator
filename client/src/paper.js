import paper from "paper/dist/paper-core";

// paper.js keeps identity-based scene graph bookkeeping, so its objects must
// never be wrapped in Vue's reactive proxies. Components track changes to them
// by reassigning the property that holds them.
for (const type of [paper.Base, paper.Point, paper.Size, paper.PaperScope]) {
  type.prototype.__v_skip = true;
}

export default paper;
