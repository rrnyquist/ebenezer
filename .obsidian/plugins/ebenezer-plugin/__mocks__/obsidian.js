class Plugin {
  constructor(app, manifest) { this.app = app; this.manifest = manifest; }
}
class PluginSettingTab {
  constructor(app, plugin) { this.app = app; this.plugin = plugin; }
}
function MarkdownView() { this.editor = { somethingSelected: () => false }; }
function TFolder(name) { this.name = name; }

function Vault() {
  this.getMarkdownFiles = () => [];
  this.cachedRead     = async () => '';
  this.getAbstractFileByPath = () => null;
}
function Workspace() {
  this.getActiveViewOfType = () => null;
}
function App() {
  this.vault     = new Vault();
  this.workspace = new Workspace();
}

module.exports = {
  Plugin,
  PluginSettingTab,
  MarkdownView,
  TFolder,
  Vault,
  Workspace,
  App,
};
