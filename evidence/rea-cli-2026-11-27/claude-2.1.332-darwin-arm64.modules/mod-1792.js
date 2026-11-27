
  const copied = view => {
    const into = new Octets(apply(lengthOf, view, []))
    apply(setBytes, into, [view])
    return into
  }

  // -- What would compile.
  const compiled = new WeakSet()
  const refusal = name =>
    new CompileError(
      name + ' does not compile here: await $.wasm.compile(source) ' +
        'answers the module',
    )
  function Module(bytes) {
    throw refusal('new WebAssembly.Module')
  }
  const calls = {
    async compile(bytes) {
      throw refusal('WebAssembly.compile')
    },
    // Instantiated in the call itself, so a start function runs on the
    // caller's own stack, under its name.
    async instantiate(source, imports = undefined) {
      if (!compiled.has(source)) {
        throw refusal('WebAssembly.instantiate over anything but a module')
      }
      return new Instance(source, imports)
    },
    // True for what $.wasm.compile would take, so feature detection is told
    // there are no threads.
    validate(bytes) {
      const view = over(
        bytes,
        'WebAssembly.validate takes an ArrayBuffer or a view of one',
      )
      if (!isWithinCap(view)) return false
      const own = copied(view)
      if (!apply(realValidate, undefined, [own])) return false
      try {
        return isRefused(own) === false
      } catch {
        throw new Range('Maximum call stack size exceeded.')
      }
    },
  }

  // -- Memory, never shared: each key is asked once, and what the real
  // constructor reads is ours and holds no `shared`.
  const MEMORY_KEYS = freeze(['address', 'initial', 'minimum', 'maximum'])
  function Memory(descriptor) {
    if (new.target === undefined) {
      throw new Mistake("WebAssembly.Memory is called with 'new'")
    }
    if (!isObject(descriptor)) {
      throw new Mistake('WebAssembly.Memory takes a descriptor object')
    }
    const read = { __proto__: null }
    for (let at = 0; at < MEMORY_KEYS.length; at += 1) {
      const value = descriptor[MEMORY_KEYS[at]]
      if (value !== undefined) read[MEMORY_KEYS[at]] = value
    }
    if (descriptor.shared) {
      throw new Mistake('WebAssembly.Memory is never shared in a hooks module')
    }
    const made = new RealMemory(read)
    const parent = new.target.prototype
    if (isObject(parent)) setParent(made, parent)
    return made
  }

  const standIn = (stand, Real) => {
    define(stand, 'prototype', { value: Real.prototype, writable: false })
    define(Real.prototype, 'constructor', { value: stand })
    return stand
  }
  for (const name of ['customSections', 'exports', 'imports']) {
    define(Module, name, describe(RealModule, name))
  }

  // An heir of an error kind may still write its own name and message, as
  // an heir of the hardened ones may.
  const ERRORS = ['CompileError', 'LinkError', 'RuntimeError', 'SuspendError']
  const overridable = (holder, key) => {
    const { value, enumerable } = describe(holder, key)
    define(holder, key, {
      get: freeze(function () { return value }),
      set: freeze(function (written) {
        if (this === holder) return
        define(this, key, {
          value: written, writable: true, enumerable: true, configurable: true,
        })
      }),
      enumerable,
      configurable: true,
    })
  }
  for (const name of ERRORS) {
    if (real[name] === undefined) continue
    for (const key of ['name', 'message', 'constructor']) {
      overridable(real[name].prototype, key)
    }
  }

  const KEPT = [
    'Instance', 'Table', 'Global', 'Tag', 'Exception', 'JSTag', 'Suspending',
    'promising', ...ERRORS,
  ]
  const members = {
    __proto__: null,
    Module: standIn(Module, RealModule),
    Memory: standIn(Memory, RealMemory),
    ...calls,
  }
  for (const name of KEPT) members[name] = real[name]
  // A member, its prototype, and every function either holds.
  const frozen = holder => {
    for (const key of Reflect.ownKeys(holder)) {
      const { value, get, set } = describe(holder, key)
      for (const held of [value, get, set]) {
        if (typeof held === 'function') freeze(held)
      }
    }
    return freeze(holder)
  }
  const reduced = {}
  for (const name of Object.keys(members)) {
    const member = members[name]
    if (member === undefined) continue
    const own = describe(member, 'prototype')?.value
    if (isObject(own)) frozen(own)
    define(reduced, name, {
      value: frozen(member),
      enumerable: describe(real, name).enumerable,
    })
  }
  define(reduced, Symbol.toStringTag, { value: 'WebAssembly' })
  define(globalThis, 'WebAssembly', {
    value: freeze(reduced),
    writable: true,
    enumerable: false,
    configurable: true,
  })

  return freeze({
    __proto__: null,
    copyOf: source => {
      const view = over(
        source,
        '$.wasm.compile takes a literal path, or bytes as an ArrayBuffer or ' +
          'a view of one',
      )
      if (!isWithinCap(view)) {
        throw new Range('$.wasm.compile takes at most 