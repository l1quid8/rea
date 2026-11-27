((host, limits) => {
  const { freeze, defineProperty, defineProperties, keys: _keys } = Object
  const _isArray = Array.isArray
  const _Map = Map
  const _stringify = JSON.stringify
  const _Error = Error
  const _TypeError = TypeError
  const _isFinite = Number.isFinite
  const { min: _min, max: _max, round: _round } = Math
  const _String = String
  const _Promise = Promise
  const _resolve = _Promise.resolve.bind(_Promise)
  const _then = _Promise.prototype.then
  const _h = h
  const instances = new _Map()
  let pending = null

  // surface.elements (types/ ClientElements), the one table every
  // instance's surface hands out: the terminal's names less Client (nothing
  // nests in a Client), Raster, Image and Progress, each a constructor over
  // this environment's h, so <Box> from it and h('Box', ...) are one tree. What
  // $.ui.resolve(e) is to a hooks module, with no $ and no hook between. A
  // Markdown draws here without onLinkPress: a surface module answers its
  // own pointer (surface.onPointer), and exportTree refuses one that has it.
  const ELEMENT_NAMES =
    ['Box', 'Text', 'Button', 'Input', 'Select', 'Link', 'Code', 'Markdown']
  const elements = { __proto__: null }
  for (const name of ELEMENT_NAMES) {
    elements[name] = freeze(props => {
      const { children, ...rest } = props ?? {}
      const childList = children === undefined
        ? []
        : _isArray(children) ? children : [children]
      return _h(name, rest, ...childList)
    })
  }
  freeze(elements)

  // The trampoline. Client code that calls it finds nothing staged.
  defineProperty(globalThis, '__surface__', {
    value: freeze({
      __proto__: null,
      run: () => {
        const staged = pending
        pending = null
        return staged === null ? undefined : staged()
      },
    }),
    enumerable: false,
    writable: false,
    configurable: false,
  })

  const fail = (message, Ctor = _Error) => { throw new Ctor(message) }
  const instanceOf = id => instances.get(id) ?? fail('no client instance ' + id)
  const listener = (fn, what) =>
    typeof fn === 'function' ? fn : fail(what + ' takes a function', _TypeError)

  function surfaceOf(id, instance) {
    const surface = { __proto__: null }
    defineProperties(surface, {
      elements: { value: elements, enumerable: true },
      state: { get: () => instance.state, enumerable: true },
      beneath: { get: () => instance.beneath, enumerable: true },
      columns: { get: () => instance.columns, enumerable: true },
      rows: { get: () => instance.rows, enumerable: true },
      isWindowFocused: {
        get: () => instance.isWindowFocused,
        enumerable: true,
      },
      isMotionReduced: {
        get: () => instance.isMotionReduced,
        enumerable: true,
      },
      setState: {
        value: next => {
          instance.state = next
          if (!instance.scheduled) {
            host.schedule(id)
            instance.scheduled = true
          }
        },
        enumerable: true,
      },
      every: {
        value: (ms, fn) => {
          listener(fn, 'every')
          const interval =
            typeof ms === 'number' && _isFinite(ms) && ms > 0 ? ms : 0
          const timer = host.startTimer(id, interval)
          instance.timers.set(timer, fn)
          return () => {
            if (instance.timers.delete(timer)) host.stopTimer(id, timer)
          }
        },
        enumerable: true,
      },
      onPointer: {
        value: fn => {
          instance.pointer = listener(fn, 'onPointer')
          return () => { if (instance.pointer === fn) instance.pointer = null }
        },
        enumerable: true,
      },
      onKey: {
        value: fn => {
          instance.key = listener(fn, 'onKey')
          return () => { if (instance.key === fn) instance.key = null }
        },
        enumerable: true,
      },
      post: {
        value: data => {
          let text
          try { text = _stringify(data) } catch (error) {
            fail('post takes plain data (' + error.message + ')', _TypeError)
          }
          if (typeof text !== 'string') {
            fail('post takes plain data, not ' + typeof data, _TypeError)
          }
          host.post(id, text)
        },
        enumerable: true,
      },
    })
    return freeze(surface)
  }

  // A length inside the room stays as told, and a cut one is to the hundredth:
  // the subtraction leaves parts of a cell as 1.870000000000001.
  const lengthIn = (room, from, length) => from >= 0 && from + length <= room
    ? length
    : _round((_min(from + length, room) - _max(from, 0)) * 100) / 100

  // What the host said is beneath, as the module reads it: shapes of ours,
  // cut to the region as last sized, whichever of the two was said last.
  function cutBeneath(instance) {
    const shapes = []
    for (const { x, y, columns, rows, kind } of instance.told) {
      const across = lengthIn(instance.columns, x, columns)
      const down = lengthIn(instance.rows, y, rows)
      const isShape = _isFinite(x + y + columns + rows) &&
        (kind === 'interface' || kind === 'conversation')
      if (isShape && across > 0 && down > 0) {
        shapes.push(freeze({
          x: _max(x, 0), y: _max(y, 0), columns: across, rows: down, kind,
        }))
      }
    }
    instance.beneath = freeze(shapes)
  }

  const PRESSABLE = {
    __proto__: null, Button: 'onPress', Input: 'onEvent', Select: 'onEvent',
  }

  // The module's tree read HERE, never by the host: every node, every
  // props value and every hover rebuilt into fresh plain structures of ours
  // (getters run here, under the call budget; a toJSON is never consulted,
  // functions and undefined drop), each element closure held under a number
  // of the instance's in its place, then one JSON text of those fresh
  // structures alone. The host parses that text; nothing of the module's
  // crosses.
  function exportTree(instance, tree) {
    const budget = { nodes: 0, values: 0, blurs: 0 }
    const tooMany = () =>
      fail('props of more than ' + limits.values + ' values')
    // Mirrors the host's plainDataProblem, one props payload at a time (the
    // count restarts per element; the tree's own bound is limits.nodes):
    // every value counts, an array by its length up front, a hole refused,
    // so an oversize or sparse array fails by name at once.
    const propsOf = value => {
      budget.values = 0
      return plain(value, 0)
    }
    const plain = (value, depth) => {
      if (++budget.values > limits.values) tooMany()
      if (value === null) return null
      const kind = typeof value
      if (kind === 'string' || kind === 'boolean') return value
      if (kind === 'number') return _isFinite(value) ? value : null
      if (kind !== 'object') return undefined
      if (depth > limits.dataDepth) {
        fail('props nesting deeper than ' + limits.dataDepth)
      }
      if (_isArray(value)) {
        if (value.length > limits.values - budget.values) tooMany()
        const out = []
        for (let i = 0; i < value.length; i++) {
          if (!(i in value)) fail('props with a hole in an array')
          const item = plain(value[i], depth + 1)
          out.push(item === undefined ? null : item)
        }
        return out
      }
      const out = {}
      for (const key of _keys(value)) {
        const item = plain(value[key], depth + 1)
        if (item !== undefined) {
          defineProperty(out, key, {
            value: item, enumerable: true, writable: true, configurable: true,
          })
        }
      }
      return out
    }
    const walk = (node, depth, inBlur) => {
      if (typeof node === 'string') return node
      if (typeof node !== 'object' || node === null || _isArray(node)) {
        fail('a child that is neither a string nor an element')
      }
      if (++budget.nodes > limits.nodes) {
        fail('a tree of more than ' + limits.nodes + ' nodes')
      }
      if (depth > limits.depth) fail('a tree deeper than ' + limits.depth)
      const tag = node.type
      if (typeof tag !== 'string') fail('an element without a type')
      if (tag === 'Client') {
        fail('a Client inside the tree; a surface module draws elements, ' +
          'not nested Clients')
      }
      if (tag === 'Raster') {
        fail('a Raster inside the tree; a hooks module draws a Raster and ' +
          'repaints it with $.ui.blit, a surface module draws elements')
      }
      if (tag === 'Image') {
        fail('an Image inside the tree; a hooks module draws an Image, a ' +
          'surface module draws elements')
      }
      if (tag === 'Progress') {
        fail('a Progress inside the tree, which a surface module cannot draw: ' +
          'build the bar from Box and Text, or draw the Progress from a hooks module')
      }
      if (tag === 'engine') {
        fail('an engine node inside the tree; nothing of the engine draws ' +
          'inside a Client')
      }
      // Svg is the desktop's alone, so surface.elements leaves it out.
      if (elements[tag] === undefined && tag !== 'Svg') {
        fail('a "' + tag + '" inside the tree, which a surface module cannot ' +
          'draw: draw with surface.elements, such as Box and Text')
      }
      if (tag === 'Markdown' && node.press !== undefined) {
        fail('a Markdown with onLinkPress inside the tree; a surface ' +
          'module answers its own pointer with surface.onPointer')
      }
      const out = { type: tag }
      if (node.props !== undefined) out.props = propsOf(node.props)
      if (node.hover !== undefined) out.hover = propsOf(node.hover)
      const { blur, overflow, overflowX, isInteractive } = out.props ?? {}
      const isBlurred = tag === 'Box' && blur !== undefined
      const isStill = tag === 'Svg' && isInteractive !== true
      if (inBlur && tag !== 'Box' && tag !== 'Text' && !isStill) {
        fail('a ' + tag + ' inside a blurred Box, which holds only Box, ' +
          'Text and a still Svg')
      }
      if (isBlurred &&
        !(typeof blur === 'number' && blur >= 0 && blur <= 