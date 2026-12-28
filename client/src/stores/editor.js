import { defineStore } from "pinia";

export const useEditorStore = defineStore("editor", {
  state: () => ({
    processes: [],
    undos: [],
    dataset: ""
  }),
  actions: {
    setDataset(dataset) {
      this.dataset = dataset;
    },
    addProcess(process) {
      this.processes.push(process);
    },
    removeProcess(process) {
      const index = this.processes.indexOf(process);
      if (index > -1) {
        this.processes.splice(index, 1);
      }
    },
    resetUndo() {
      this.undos = [];
    },
    addUndo(action) {
      this.undos.push(action);
    },
    undo() {
      const action = this.undos.pop();
      if (action != null) {
        action.undo();
      }
    },
    removeUndos(action) {
      this.undos = this.undos.filter((undo) => undo.action !== action);
    }
  }
});
