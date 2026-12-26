const assert = require("node:assert/strict")
const fs = require("node:fs")
const vm = require("node:vm")
const template = fs.readFileSync("docs/betsheets/all-sports-inline.html", "utf8")
const script = template.split("<script>")[1].split("</script>")[0]

class Element {
  children = []
  selectedIndex = 0
  append(child) { this.children.push(child) }
  replaceChildren() { this.children = [] }
  add(option) { this.append(option) }
  get options() { return this.children }
  get value() { return this.options[this.selectedIndex].value }
  setAttribute() {}
}

function mount(widgetState) {
  const listeners = []
  const writes = []
  // The host can delay its state echo until after both boards have saved.
  const window = {
    openai: {widgetState, setWidgetState: async state => writes.push(state)},
    addEventListener(name, fn) {
      if (name === "openai:set_globals") listeners.push(fn)
    },
  }
  function board(id, extra = {}) {
    const nodes = {}
    const root = {id, querySelector: key => nodes[key] ??= new Element()}
    root.querySelector("[data-source]").textContent = JSON.stringify({
      benchmark: "External", rows: [1, -1].map(ev => ({ev, details: []})), ...extra,
    })
    const document = {getElementById: key => key === id && root, createElement: () => new Element()}
    vm.runInNewContext(script.replaceAll("sports-board", id), {
      window, document, Option: class { constructor(value) { this.value = value } },
    })
    const view = nodes[".filters"].children[0].children[0]
    return {
      views() { return view.options.map(o => o.value) },
      consensus() { view.selectedIndex = 2; view.onchange() },
      all() { view.selectedIndex = 1; view.onchange() },
      reset() { nodes["[data-reset]"].onclick() },
      rows() { return nodes.tbody.children.length / 2 },
      expand() { nodes.tbody.children[0].children[0].children[0].onclick() },
      expanded() { return !nodes.tbody.children[1].hidden },
    }
  }
  return {
    board, a: board("nfl"), b: board("nhl"), writes,
    emit(state) {
      window.openai.widgetState = state
      for (const fn of listeners) fn({detail: {globals: {widgetState: state}}})
    },
  }
}

const initial = {modelContent: {title: "Sports"}, privateContent: {other: 42}}
const {a, b, writes, emit} = mount(initial)
a.all()
assert.equal(a.rows(), 2)
b.expand()
emit(writes[0])
assert.equal(b.rows(), 1)
assert.ok(b.expanded())
b.all()
a.reset()
assert.equal(writes[2].privateContent.other, 42)
assert.deepEqual(writes[2].modelContent, initial.modelContent)
b.expand()
emit(writes[2])
emit({privateContent: {other: 43}})
assert.ok(b.expanded())
assert.equal(writes.length, 3)
const restored = mount(writes[2])
assert.equal(restored.a.rows(), 1)
assert.equal(restored.b.rows(), 2)
restored.a.expand()
restored.emit(writes[0])
assert.equal(restored.a.rows(), 2)
assert.equal(restored.b.rows(), 2)

const pending = mount(initial)
pending.a.all()
pending.b.all()
const both = mount(pending.writes[1])
assert.equal(both.a.rows(), 2)
assert.equal(both.b.rows(), 2)
both.emit({privateContent: {other: 43}})
both.a.reset()
assert.equal(both.writes[0].privateContent.other, 43)
assert.equal(mount(both.writes[0]).b.rows(), 2)

const preview = mount(initial)
assert.deepEqual(preview.a.views(), ["Positive EV", "All rows"])
const payload = {consensusLabel: "Three-model moneyline consensus",
  rows: [1, 2, 3, 4, -1].map(ev => ({ev, consensus: ev <= 3, details: []}))}
const football = preview.board("ncaafb", payload)
assert.equal(football.rows(), 4)
football.consensus()
assert.equal(football.rows(), 3)
assert.equal(mount(preview.writes[0]).board("ncaafb", payload).rows(), 3)
football.all()
assert.equal(football.rows(), 5)
football.reset()
assert.equal(football.rows(), 4)
