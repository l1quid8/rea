// @bun @bytecode
// (c) Anthropic PBC. All rights reserved. Use is subject to the Legal Agreements outlined here: https://code.claude.com/docs/en/legal-and-compliance.

// Version: 2.1.332
import{Ke}from"/$bunfs/root/chunk-bhankhfx.js";import{b}from"/$bunfs/root/chunk-kn4g4q73.js";import{w}from"/$bunfs/root/chunk-0sar3p2s.js";import{_}from"/$bunfs/root/chunk-7f9wwz2z.js";import{gi}from"/$bunfs/root/chunk-9pm36188.js";import{Xl}from"/$bunfs/root/chunk-0vgkwwm6.js";import{u4,yCe,i8t}from"/$bunfs/root/chunk-tet53gzg.js";import{__,Kqt,W_e,rMo,M9i,iMo}from"/$bunfs/root/chunk-km4qswn9.js";import{oPt,nHo}from"/$bunfs/root/chunk-aryrg9eq.js";import{Okt,Gdo,Aza,zdo,DQo,S8e,yon,FQo,Kdo,$Qo,UQo,Mza,BQo,qdo,WQo,jQo,GQo,Ikt,Ydo,Xdo,Mkt,r1t,LHn,VQo,KQo,zza,Jdo,qQo,Qdo,YQo}from"/$bunfs/root/chunk-5qb41h5g.js";import{UM,bYi}from"/$bunfs/root/chunk-gk6y0e50.js";import{JQo,Son}from"/$bunfs/root/chunk-4y1nzcf1.js";import{J2e,Wfo,jfo,Gfo,Frn,wEt,zfo,nor,$rn,bLn,kLn,Urn}from"/$bunfs/root/chunk-ca8yb2et.js";import{Tg}from"/$bunfs/root/chunk-57v627ze.js";import{AsyncLocalStorage as se}from"async_hooks";import{types as S}from"util";import*as F from"vm";function h(e,t,r){try{Object.defineProperty(e,t,{value:r,writable:!0,enumerable:!0,configurable:!0})}catch{throw new yon(t)}}function V(e){Object.setPrototypeOf(e,null);try{delete e.constructor,delete e.prototype}catch{}return e}var ae=new Set(["message","name","stack","then","toJSON","toString","valueOf"]);function ie(e,t){let r=F.runInContext(Kdo,e,{importModuleDynamically:t}),o=E(`(() => {
      // Capture intrinsics in closure NOW (literal-eval time, pre-user-code).
      // Global identifiers inside these function bodies resolve at CALL time
      // via globalThis \u2014 hardenVMIntrinsics freezes the String/Object
      // constructor OBJECTS but the globalThis bindings stay writable, so VM
      // code can reassign globalThis.String and a call-time lookup would use
      // it (same convention as createVMClone in vmHardening.ts). The
      // value-captured members below (Err/errorNames) are immune by
      // construction, and stringify and toStr call what is captured here.
      const _String = String, _keys = Object.keys,
            _defineProperty = Object.defineProperty, _isArray = Array.isArray,
            _Error = Error, _TypeError = TypeError, _parse = JSON.parse,
            _stringify = JSON.stringify, _apply = Reflect.apply,
            _Promise = Promise
      // Intrinsics for the rebuild* builders, captured for the same reason. The
      // builders read a source through these, a typed-array index or a descriptor:
      // never a named or symbol property by Get, its prototype or its iterator.
      const _Map = Map, _Set = Set, _RegExp = RegExp, _DataView = DataView,
            _ArrayBuffer = ArrayBuffer, _Uint8Array = Uint8Array, _Date = Date,
            _WeakMap = WeakMap, _WeakSet = WeakSet,
            _AggregateError = AggregateError, _isView = ArrayBuffer.isView,
            _min = Math.min, _gOPD = Object.getOwnPropertyDescriptor,
            _getProto = Object.getPrototypeOf, _ownKeys = Reflect.ownKeys
      const _getter = (proto, key) => _gOPD(proto, key).get
      const _TypedArrayProto = _getProto(Int8Array.prototype)
      // The length getter gives 0 for a detached or out-of-bounds view.
      const _taName = _getter(_TypedArrayProto, Symbol.toStringTag),
            _taLength = _getter(_TypedArrayProto, 'length')
      const _taCtors = { __proto__: null,
        Int8Array, Uint8Array, Uint8ClampedArray, Int16Array, Uint16Array,
        Int32Array, Uint32Array, Float32Array, Float64Array,
        BigInt64Array, BigUint64Array,
        ...(typeof Float16Array !== 'undefined' ? { Float16Array } : {}),
      }
      const _dvBuffer = _getter(DataView.prototype, 'buffer'),
            _dvByteOffset = _getter(DataView.prototype, 'byteOffset'),
            _dvByteLength = _getter(DataView.prototype, 'byteLength'),
            _abByteLength = _getter(ArrayBuffer.prototype, 'byteLength'),
            _dateGetTime = Date.prototype.getTime
      const _mapEntries = Map.prototype.entries,
            _mapSize = _getter(Map.prototype, 'size'),
            _mapIterNext = _getProto(new Map().entries()).next,
            _setValues = Set.prototype.values,
            _setSize = _getter(Set.prototype, 'size'),
            _setIterNext = _getProto(new Set().values()).next
      // Every built-in Error class this engine has, the same list the
      // intrinsics are frozen from (vmHardening.ts).
      const _SuppressedError = globalThis.SuppressedError
      const _errorClasses = [
        Error, EvalError, RangeError, ReferenceError, SyntaxError, TypeError,
        URIError, AggregateError, _SuppressedError,
      ].filter(C => typeof C === 'function')
      const _errorCtors = { __proto__: null }
      for (const C of _errorClasses) _errorCtors[C.name] = C
      // A copy that stopped at MAX_VM_ARRAY_LENGTH says so where the model
      // will read it: its true size, as an own property inspect prints.
      const _markTruncated = (out, size) => {
        if (size > ${Tg}) {
          _defineProperty(out, 'truncatedFrom', { value: size, writable: true, enumerable: true, configurable: true })
        }
        return out
      }
      // RegExp.prototype.flags reads each flag by a property Get on the
      // instance, which an own accessor would intercept; the per-flag getters
      // read the slot. A flag this engine lacks is skipped.
      const _reSource = _getter(RegExp.prototype, 'source')
      const _reFlags = [
        ['d', 'hasIndices'], ['g', 'global'], ['i', 'ignoreCase'],
        ['m', 'multiline'], ['s', 'dotAll'], ['u', 'unicode'],
        ['v', 'unicodeSets'], ['y', 'sticky'],
      ].map(([ch, name]) => [ch, _gOPD(RegExp.prototype, name)?.get])
       .filter(([, get]) => get !== undefined)
      // At most MAX_VM_ARRAY_LENGTH results: a longer walk is host work the vm
      // timeout cannot interrupt.
      const _drain = (it, next) => {
        const out = []
        while (out.length < ${Tg}) {
          const r = _apply(next, it, [])
          if (r.done) break
          out[out.length] = r.value
        }
        return out
      }
      // Single error-message extractor for EVERY catch in this literal
      // (also exported as errMsg). Read .message ONCE \u2014 a stateful accessor
      // can return a string to a typeof check and a hostile VM value to a
      // re-read, smuggling a non-string into {error} objects that cross to
      // the host. String() fallback via the captured intrinsic; never
      // throws ('<unprintable thrown value>' for poison getters), so a
      // throwing getter can't turn an {error} return into a raw rejection.
      const _errStr = (e) => {
        try {
          const m = e?.message
          return typeof m === 'string' ? m : _String(e)
        } catch {
          return '<unprintable thrown value>'
        }
      }
      // .stack under the same rules (exported as errStack): one read, a
      // string or nothing, never throws.
      const _errStack = (e) => {
        try {
          const s = e?.stack
          return typeof s === 'string' ? s : ''
        } catch {
          return ''
        }
      }
      // MCP inner-call failures cross the realm boundary by NAME: the
      // host-side wrapper throws an error named MCP_INNER_TOOL_ERROR_NAME
      // (toolWrappers.ts, flag-gated), and this rebuilds it as a VM-realm
      // Error so the script's catch never holds a host-realm object (a host
      // Error would be a sandbox escape via e.constructor.constructor). Each
      // property is read ONCE and typeof-gated (stateful-accessor hygiene,
      // same as _errStr); only string primitives cross, and .detail is
      // re-parsed from JSON with VM-realm _parse so the object is VM-owned.
      const _throwMcpVM = (e) => {
        const err = new _Error(_errStr(e))
        _defineProperty(err, 'name', { value: '${S8e}', configurable: true, writable: true })
        const t = e?.toolName
        if (typeof t === 'string') {
          _defineProperty(err, 'toolName', { value: t, enumerable: true, configurable: true, writable: true })
        }
        const m = e?.error
        _defineProperty(err, 'error', { value: typeof m === 'string' ? m : _errStr(e), enumerable: true, configurable: true, writable: true })
        const d = e?.detailJson
        if (typeof d === 'string') {
          try {
            _defineProperty(err, 'detail', { value: _parse(d), enumerable: true, configurable: true, writable: true })
          } catch {}
          // Also stamp detailJson (non-enumerable plumbing) so the rebuilt
          // error round-trips through a SECOND _throwMcpVM: a helper whose
          // tool is an MCP tool (an SDK MCP server may register one under a
          // bare name such as Read) re-enters wrap()'s catch with the
          // rebuilt error (rejections propagate by identity), and without
          // this the second pass reads e?.detailJson === undefined and
          // silently drops .detail, breaking the advertised e.detail
          // contract on the nested path.
          try {
            _defineProperty(err, 'detailJson', { value: d, enumerable: false, configurable: true, writable: true })
          } catch {}
        }
        throw err
      }
      // ScriptOverError crosses by name too, with its message only.
      const _throwScriptOverVM = (e) => {
        const err = new _Error(_errStr(e))
        _defineProperty(err, 'name', { value: '${Son}', configurable: true, writable: true })
        throw err
      }
      // A VM promise that settles with what call() returns. VM code never awaits
      // a host promise: on engines with the bug, the next thenable awaited after
      // one gets a host-realm resolving function. Promise.resolve does not help.
      // The call runs in the executor so a stack overflow on entry comes before
      // any host work. A throw and a rejection reach wrap's catch as before.
      const _viaVM = (call) => new _Promise((resolve, reject) => {
        const returned = call()
        const then = returned !== null && typeof returned === 'object' ? returned.then : undefined
        if (typeof then === 'function') _apply(then, returned, [resolve, reject])
        else resolve(returned)
      })
      return {
      arr: () => [],
      obj: () => ({}),
      parseJson: (text) => _parse(text),
      // toString gives the JSON back, so that JSON.parse(value) works as it did
      // on the text. A member named toString stays the data it is.
      parseJsonPrintedAsJson: (text) => {
        const value = _parse(text)
        if (value !== null && typeof value === 'object' && _gOPD(value, 'toString') === undefined) {
          _defineProperty(value, 'toString', {
            value: function toString() {
              'use strict'
              try { const str = _stringify(value); return str } catch { return '[object Object]' }
            },
            writable: true,
            configurable: true,
            enumerable: false,
          })
        }
        return value
      },
      stringifyShowing: (v, shown) => {
        'use strict'
        const str = _stringify(v, (_key, member) => { const text = shown(member); return text ?? member }, 2)
        return str
      },
      wrap: (hostFn, cloneFn, sanitizeFn) => (...args) => {
        // tool() means tool({}), as for a direct call. An explicit undefined is passed on,
        // and the tool's schema refuses it: it is usually a value the script failed to set.
        const input = args.length === 0 ? {} : args[0]
        const p = (async () => {
          // INTAKE sanitize, VM-side (\uD83D\uDEE1\uFE0F HIGH, \xA710.5.12): hostFn's input is
          // otherwise a live VM reference whose get/ownKeys traps would
          // receive HOST-realm argArrays when host code (zod parse, the
          // consent param walk) reads it on V8. The walk runs here in the
          // VM, so traps only ever see VM-realm arguments; hostFn receives
          // inert data-property containers, or text (toolInputOf).
          try { return cloneFn(await _viaVM(() => hostFn(sanitizeFn ? sanitizeFn(input) : input))) }
          catch (e) {
            // Read .name ONCE (stateful-accessor hygiene, as _errStr).
            const n = e?.name
            if (n === '${S8e}') _throwMcpVM(e)
            if (n === '${Son}') _throwScriptOverVM(e)
            // A call refused for its arguments (unwritableArguments.ts) also
            // crosses by name. Only the message, a string, goes into the
            // VM-realm error that the script catches.
            if (n === '${jQo}') throw new _TypeError(_errStr(e))
            return { error: _errStr(e) }
          }
        })()
        // With the stack nearly full, p.catch() can itself overflow. p must
        // still be returned, or nothing can handle its rejection. The catch {}
        // stays empty: even reading the error there can overflow again.
        try { p.catch(() => {}) } catch {}
        return p
      },
      wrapN: (hostFn, cloneFn, sanitizeFn) => (...args) => {
        const p = (async () => {
          // Same intake sanitize as wrap, per positional arg.
          try { return cloneFn(await _viaVM(() => hostFn(...(sanitizeFn ? args.map(a => sanitizeFn(a)) : args)))) }
          catch (e) {
            // Read .name ONCE (stateful-accessor hygiene, as _errStr).
            const n = e?.name
            if (n === '${S8e}') _throwMcpVM(e)
            if (n === '${Son}') _throwScriptOverVM(e)
            return { error: _errStr(e) }
          }
        })()
        try { p.catch(() => {}) } catch {}
        return p
      },
      resolveDeep: async (v, cloneFn) => {
        // This catch's return is the one resolveDeep exit that bypasses
        // cloneFn, so every member of the {error} value MUST be a
        // primitive \u2014 _errStr guarantees a string, keeping raw VM objects
        // from crossing the boundary by identity. This exit IS reachable
        // for MCP rejections: a script ENDING on an unawaited MCP call
        // (e.g. last expression \`o.x = mcp__server__tool({})\`) returns the
        // pending promise inside the transpiler envelope, awaitVM unwraps
        // only the IIFE promise down to the envelope (null-proto, no
        // .then), and the inner promise first settles here. Mirror the
        // per-key marker so the failure value is never a bare
        // success-shaped {error} \u2014 but primitives ONLY: unlike the per-key
        // catch below, nothing on this exit passes through cloneFn, so
        // embedding e.detail (an object \u2014 and on an impostor, a hostile
        // getter's Proxy) would cross by identity. The raw body text is
        // already in the error string; consumers can parse it. (The
        // marker itself is normal-proto, matching the per-key marker it
        // mirrors \u2014 null-proto bought nothing here: the VM's
        // Object.prototype is frozen by hardenVMIntrinsics, and the host
        // .then-probes only the envelope, never the inner value. Note
        // util.inspect still prefixes BOTH markers' tool_result
        // renderings \u2014 the frozen intrinsics accessorize
        // Object.prototype.constructor, defeating inspect's plain-object
        // fast path regardless of prototype; the realm-safe fix would be
        // a host-side rebuild of this primitive-only value, deliberately
        // not added at this boundary.)
        try { v = await v } catch (e) {
          // try-guarded reads keep this catch total (resolveDeep must never
          // reject): a hostile rejection value with a throwing name/toolName
          // getter degrades to the bare-{error} shape, same as _errStr's
          // own throw discipline.
          let n; try { n = e?.name } catch {}
          if (n === '${S8e}') {
            const failure = { error: _errStr(e), mcpToolError: true }
            let t; try { t = e?.toolName } catch {}
            if (typeof t === 'string') {
              _defineProperty(failure, 'toolName', { value: t, writable: true, enumerable: true, configurable: true })
            }
            return {__proto__: null, v: failure}
          }
          return {__proto__: null, v: { error: _errStr(e) }}
        }
        // Not a view: listing a typed array's keys costs one string per element.
        if (v !== null && typeof v === 'object' && !_isArray(v) && !_isView(v)) {
          try {
            for (const k of _keys(v)) {
              try {
                const val = v[k]
                if (val === null || typeof val !== 'object' || typeof val.then !== 'function') continue
                _defineProperty(v, k, { value: await val, writable: true, enumerable: true, configurable: true })
              } catch (e) {
                // o.*-assigned promises are awaited only here, at return
                // time \u2014 there is no script left to throw into, so a
                // rejected MCP call can't keep the throw contract on this
                // path. Second-best: carry the marker + toolName so the
                // failure value is discriminable from data (a bare {error}
                // is exactly the success-shaped value the MCP throw
                // contract exists to eliminate). Try-guarded reads keep
                // this catch total, mirroring the top-level catch above: a
                // throwing getter on the rejection value would otherwise
                // throw INSIDE this catch, escape to the enclosing for-loop
                // try, and silently abort auto-await of every remaining
                // o.* key (dropping innocent pending tool calls).
                let failure
                let n; try { n = e?.name } catch {}
                if (n === '${S8e}') {
                  failure = { error: _errStr(e), mcpToolError: true }
                  let t; try { t = e?.toolName } catch {}
                  if (typeof t === 'string') {
                    _defineProperty(failure, 'toolName', { value: t, writable: true, enumerable: true, configurable: true })
                  }
                  // The rejection here is normally the _throwMcpVM-rebuilt
                  // VM error, which carries .detail already parsed
                  // (VM-realm); an impostor's throwing getter degrades to
                  // a detail-less failure value.
                  let d; try { d = e?.detail } catch {}
                  if (d !== null && typeof d === 'object') {
                    _defineProperty(failure, 'detail', { value: d, writable: true, enumerable: true, configurable: true })
                  }
                } else {
                  failure = { error: _errStr(e) }
                }
                _defineProperty(v, k, { value: failure, writable: true, enumerable: true, configurable: true })
              }
            }
          } catch {}
        }
        try { return {__proto__: null, v: cloneFn(v)} } catch { return {__proto__: null, v: undefined} }
      },
      awaitVM: async (v) => v,
      // ENTRY trampoline for every host function VM code can call through
      // Sealers.fn. Invariant: VM code only ever [[Call]]s this VM-realm
      // arrow, never hostFn itself, so an engine error raised on entering the
      // callee (stack exhaustion) is created in THIS realm; and whatever
      // hostFn throws \u2014 a host DOMException from atob, a VMContextPoisonedError,
      // a throwVM Error, or an engine RangeError raised inside the host frame \u2014
      // is caught HERE and rebuilt as a VM Error from a primitive string. The
      // catch runs no host code: _errStr reads .message VM-side (a host-side
      // read would hand a Proxy trap a host-realm args array, \xA710.5.12 \u2014
      // pinned by the poison-proxy suite in vmContextEscape.test.ts) and
      // _apply/_Error are the captured intrinsics, so a secondary failure
      // inside the catch is VM-realm too. Ordinary (non-null-proto) arrow: its
      // constructor chain is this realm's Function, like wrap()'s products.
      // (wrap/wrapN/resolveDeep above enter their host functions directly,
      // inside VM-side try/catch blocks whose catch yields only VM-realm
      // values; the thrown host value never reaches the script there either.)
      sealFn: (hostFn) => (...args) => {
        try { return _apply(hostFn, undefined, args) }
        catch (e) { throw new _Error(_errStr(e)) }
      },
      // Capped index copy into a fresh array of the same kind; an index read on
      // a typed array reaches no accessor and no prototype. undefined for a
      // kind this literal does not know.
      rebuildTypedArray: (v) => {
        const C = _taCtors[_apply(_taName, v, [])]
        if (C === undefined) return undefined
        const length = _apply(_taLength, v, [])
        const n = _min(length, ${Tg})
        const out = new C(n)
        for (let i = 0; i < n; i++) out[i] = v[i]
        return _markTruncated(out, length)
      },
      // A DataView's ArrayBuffer sits in an internal slot, not a property, and
      // host inspect prints it: copy the bytes (capped) into a fresh buffer.
      // byteLength throws for a detached buffer.
      rebuildDataView: (v) => {
        const length = _apply(_dvByteLength, v, [])
        const n = _min(length, ${Tg})
        const src = new _Uint8Array(_apply(_dvBuffer, v, []), _apply(_dvByteOffset, v, []), n)
        const buf = new _ArrayBuffer(n)
        const dst = new _Uint8Array(buf)
        for (let i = 0; i < n; i++) dst[i] = src[i]
        return _markTruncated(new _DataView(buf), length)
      },
      // As rebuildDataView. A detached buffer has length 0, and a Uint8Array
      // over it throws.
      rebuildArrayBuffer: (v) => {
        const length = _apply(_abByteLength, v, [])
        const n = _min(length, ${Tg})
        const src = new _Uint8Array(v, 0, n)
        const buf = new _ArrayBuffer(n)
        const dst = new _Uint8Array(buf)
        for (let i = 0; i < n; i++) dst[i] = src[i]
        return _markTruncated(buf, length)
      },
      rebuildDate: (v) => new _Date(_apply(_dateGetTime, v, [])),
      // Host inspect prints "<items unknown>" for either, so an empty one
      // renders as the script's did.
      weakMapNew: () => new _WeakMap(),
      weakSetNew: () => new _WeakSet(),
      // Rebuilt from its slots, flag by flag (see _reFlags). lastIndex is always
      // an own data property, so the descriptor read finds it.
      rebuildRegExp: (v) => {
        let flags = ''
        for (let i = 0; i < _reFlags.length; i++) {
          if (_apply(_reFlags[i][1], v, [])) flags += _reFlags[i][0]
        }
        const out = new _RegExp(_apply(_reSource, v, []), flags)
        const last = _gOPD(v, 'lastIndex')
        if (last !== undefined && typeof last.value === 'number') out.lastIndex = last.value
        return out
      },
      // A fresh Error of the source's class, from primitives. stack is always
      // overwritten: the engine's own names this builder's frames. Listing the
      // keys last fills in the lazy properties here (see readError).
      rebuildError: (className, message, name, stack) => {
        const C = _errorCtors[className] ?? _Error
        const out = C === _AggregateError
          ? new C([], message)
          : C === _SuppressedError
            ? new C(undefined, undefined, message)
            : new C(message)
        if (typeof name === 'string' && name !== (className ?? 'Error')) {
          _defineProperty(out, 'name', { value: name, writable: true, configurable: true })
        }
        _defineProperty(out, 'stack', {
          value: typeof stack === 'string' ? stack : undefined,
          writable: true, configurable: true,
        })
        _ownKeys(out)
        return out
      },
      // What the host needs of a script's Error, read here and not from a host
      // frame. JavaScriptCore builds an Error's own stack on the first listing of
      // its keys or read of its stack, coercing the message to do it; asked from
      // here, a message object's toString runs in a VM frame. Under V8 the stack
      // is formatted in the frame that first reads it, so the reads are here too.
      // Lists the keys first, then takes message, name and
      // stack as text (a string as it is; a number, boolean or bigint coerced;
      // anything else undefined) and at most MAX_VM_ARRAY_LENGTH string keys.
      // undefined if any of it throws.
      readError: (e) => {
        try {
          _ownKeys(e)
          const text = (key) => {
            const d = _gOPD(e, key)
            const value = d !== undefined && 'value' in d ? d.value : undefined
            const kind = typeof value
            return kind === 'string' ? value
              : kind === 'number' || kind === 'boolean' || kind === 'bigint' ? _String(value)
              : undefined
          }
          const read = { __proto__: null, message: text('message'), name: text('name'), stack: text('stack'), keys: [] }
          const all = _ownKeys(e)
          for (let i = 0; i < all.length && read.keys.length < ${Tg}; i++) {
            if (typeof all[i] === 'string') read.keys[read.keys.length] = all[i]
          }
          return read
        } catch { return undefined }
      },
      // What the model reads where a value could not be copied. Plain words,
      // fixed and short, made here.
      promiseWords: '[a promise that was not awaited: add await to get its value]',
      droppedWords: (what) => '[' + what + ' that could not be copied out of the script]',
      mapEntries: (m) => _drain(_apply(_mapEntries, m, []), _mapIterNext),
      setValues: (s) => _drain(_apply(_setValues, s, []), _setIterNext),
      mapNew: (m) => _markTruncated(new _Map(), _apply(_mapSize, m, [])),
      setNew: (s) => _markTruncated(new _Set(), _apply(_setSize, s, [])),
      // Error prototype to class name: no property of the source is read for it.
      errorNames: new _Map(_errorClasses.map(C => [C.prototype, C.name])),
      // Bare, unlike the two below: it only gets primitive strings, so it runs no script code.
      Err: Error,
      // VM frames around the intrinsics: see Sealers.toStr. Strict, so a script's
      // method never gets one as .caller. No tail call: it would drop the frame.
      stringify: (v, r, sp) => { 'use strict'; const str = _stringify(v, r, sp); return str },
      toStr: (v) => { 'use strict'; const str = _String(v); return str },
      errMsg: _errStr,
      errStack: _errStack,
      }
    })()`,e,r),i=E(GQo(),e,r);function p(n){let s;try{s=o.errMsg(n)}catch{return"<unprintable thrown value>"}return typeof s==="string"?s:"<unprintable thrown value>"}function d(n){let s;try{s=o.errStack(n)}catch{return""}return typeof s==="string"?s:""}let l=new WeakMap,y=!1,x={object:Object.getPrototypeOf(o.obj()),array:Object.getPrototypeOf(o.arr())};function M(n){let s=n!==null&&typeof n==="object"?l.get(n):void 0;try{return s!==void 0&&Aza(n,2*s,x)?o.stringify(n):void 0}catch{return}}function R(n){if(!y)return o.stringify(n,null,2);let s=new Map,c=(g)=>{if(g===null||typeof g!=="object")return;if(l.has(g)&&!s.has(g))s.set(g,M(g));return s.get(g)};return c(n)??o.stringifyShowing(n,o.sealFn(V(c)))}class T extends WeakMap{get(n){let s=super.get(n);if(s!==void 0)return s;let c=M(n);if(c!==void 0)this.set(n,c);return c}}function m(n,s=new WeakMap){if(typeof n==="function")return;if(n===null||typeof n!=="object")return n;if(Xl(n))return;let c=Okt(n);if(c!==void 0){if(!Gdo(n))return o.parseJson(c);let u=o.parseJsonPrintedAsJson(c);return l.set(u,c.length),y=!0,u}let g=s.get(n);if(g!==void 0)return g;if(S.isPromise(n))return o.promiseWords;let P=S.isTypedArray(n)?o.rebuildTypedArray:S.isDataView(n)?o.rebuildDataView:S.isArrayBuffer(n)?o.rebuildArrayBuffer:S.isRegExp(n)?o.rebuildRegExp:S.isDate(n)?o.rebuildDate:S.isWeakMap(n)?o.weakMapNew:S.isWeakSet(n)?o.weakSetNew:void 0;if(P!==void 0){let u;try{u=P(n)}catch{u=void 0}if(u===void 0)return f(A(n));return s.set(n,u),u}if(S.isMap(n))return re(n,s);if(S.isSet(n))return ne(n,s);if(S.isNativeError(n))return oe(n,s);if(Array.isArray(n)){let u=o.arr();s.set(n,u);let C=Number.isSafeInteger(n.length)?n.length:0,I=Math.min(C,Tg);for(let O=0;O<I;O++){let N=Object.getOwnPropertyDescriptor(n,O);u[O]=m(N&&"value"in N?N.value:void 0,s)}return u.length=C,u}let v=o.obj();s.set(n,v);for(let u of Object.keys(n)){let C=Object.getOwnPropertyDescriptor(n,u);Object.defineProperty(v,u,{value:m(C&&"value"in C?C.value:void 0,s),writable:!0,enumerable:!0,configurable:!0})}return v}let a=new Set;function f(n){let s=o.droppedWords(n);return a.add(s),s}function k(n,s){if(n===void 0&&s!==void 0)return!1;return!(typeof n==="string"&&n!==s&&a.has(n))}function A(n){return S.isTypedArray(n)?"a typed array":S.isDataView(n)?"a DataView":S.isArrayBuffer(n)?"an ArrayBuffer":S.isRegExp(n)?"a RegExp":S.isDate(n)?"a Date":"a value"}function re(n,s){let c;try{c=o.mapEntries(n)}catch{return f("a Map")}let g=o.mapNew(n);s.set(n,g);let P=c.length;for(let v=0;v<P;v++){let u=c[v],C=m(u[0],s);if(!k(C,u[0]))continue;Map.prototype.set.call(g,C,m(u[1],s))}return g}function ne(n,s){let c;try{c=o.setValues(n)}catch{return f("a Set")}let g=o.setNew(n);s.set(n,g);let P=c.length;for(let v=0;v<P;v++){let u=m(c[v],s);if(!k(u,c[v]))continue;Set.prototype.add.call(g,u)}return g}function oe(n,s){let c=o.readError(n);if(c===void 0)return f("an Error");let{message:g,name:P,stack:v}=c,u;try{u=o.rebuildError(o.errorNames.get(Object.getPrototypeOf(n)),typeof g==="string"?g:"",typeof P==="string"?P:void 0,typeof v==="string"?v:void 0)}catch{return f("an Error")}s.set(n,u);let C=c.keys,I=Math.min(C.length,Tg);for(let O=0;O<I;O++){let N=C[O];if(typeof N!=="string"||ae.has(N))continue;let j=Object.getOwnPropertyDescriptor(n,N);if(j===void 0||!("value"in j))continue;let U=m(j.value,s);if(U===void 0&&j.value!==void 0)continue;Object.defineProperty(u,N,{value:U,writable:!0,enumerable:j.enumerable===!0,configurable:!0})}return u}return{fn:(n)=>o.sealFn(V((...s)=>n(...s))),clone:m,throwVM:(n)=>{throw new o.Err(n)},rejectImport:r,stringify:o.stringify,stringifyForLog:R,toStr:o.toStr,errMsg:p,errStack:d,asyncData:(n)=>{let s=V((c)=>n(i8t(c)));return o.wrap(s,m,i)},asyncDataN:(n)=>{let s=V((...c)=>n(...c));return o.wrapN(s,m)},resolveDeep:(n)=>o.resolveDeep(n,(s)=>m(s,new T)),awaitVM:o.awaitVM}}function z(e,t){let r=Object.getOwnPropertyDescriptor(e,t);return r&&"value"in r?r.value:void 0}function D(e,t){return t.map((r)=>{if(typeof r==="string")return r;try{return e.stringifyForLog(r)}catch{return e.toStr(r)}}).join(" ")}function J(e,t,r){let o=r1t()[r],i=LHn(o),p=(...d)=>{let l={};for(let y=0;y<i.length;y++)l[i[y].name]=le(e,i[y],d[y]);return Mkt[r](t(),l)};switch(o.mode){case"async":return e.asyncDataN(p);case"sync":return e.fn((...d)=>{let l=p(...d);return typeof l==="object"||typeof l==="function"?e.clone(l):l});case"notify":return e.fn((...d)=>void p(...d))}}function le(e,{type:t,optional:r},o){switch(t){case"string":return r&&o===void 0?void 0:e.toStr(o);case"number":return typeof o==="number"?o:void 0;case"boolean":return o===!0;case"any":throw Error("REPL: internal error: no op that this VM is handed takes such an argument.")}}function G({vmContext:e,vmGlobal:t,sealers:r,current:o,timers:i,mayLeaveUnquoted:p},d){let l=(a)=>J(r,o,a),y=(a)=>r.fn((...f)=>Mkt.console(o(),{level:a,line:D(r,f)})),x=r.fn((...a)=>Mkt.log(o(),{line:D(r,a)})),M=r.fn((...a)=>Mkt.consoleToRing(o(),{line:D(r,a)}));h(e,"console",__()?{__proto__:null,log:M,info:M,debug:M,error:M,warn:M,tail:l("consoleTail"),buffer:l("consoleBuffer"),dropped:l("consoleDropped")}:{__proto__:null,log:x,info:y("info"),debug:y("debug"),error:y("error"),warn:y("warn")}),h(e,"log",x),h(e,"self",t);for(let a of d)h(e,a,r.asyncData((f)=>o().callToolAsSent(a,f)));h(e,"searchTools",r.asyncDataN((a,f)=>Mkt.searchTools(o(),{query:typeof a==="string"?a:void 0,typeOf:typeof a,max:typeof f==="number"?f:void 0}))),h(e,"describeTool",r.asyncDataN((a)=>Mkt.describeTool(o(),{name:typeof a==="string"?a:void 0,typeOf:typeof a})));let R=E('(f) => { try { if (typeof f === "function") f() } catch {} }',e,r.rejectImport),T=(a,f,k,A)=>typeof a!=="function"?0:i.arm(o(),typeof f==="number"?f:void 0,k,()=>R(a),A===void 0?void 0:()=>R(A));h(e,"setTimeout",r.fn((a,f)=>T(a,f,!1))),h(e,"clearTimeout",l("clearTimer")),h(e,"setInterval",r.fn((a,f)=>T(a,f,!0))),h(e,"clearInterval",l("clearTimer")),h(e,"atob",l("atob")),h(e,"btoa",l("btoa"));let m=DQo();try{ce(e,r,l,p,m,r.fn((a,f,k)=>void T(a,f,!1,k)))}catch(a){if(FQo(a))throw a;throw new yon("(script globals)")}}function ce(e,t,r,o,i,p){let l=E(i,e,t.rejectImport)(r("sh"),zdo,Xdo(),r("notePartialOutput"),o,r("placeCheckIsOff"));h(e,"$",l.$),h(e,"preview",l.preview);let x=E(BQo,e,t.rejectImport)(r("readFile"),r("writeFile"),r("editOnce"),r("note"),r("noteMissedEdit"),p);for(let a of["edit","write","file","sleep"])h(e,a,x[a]);let R=E(WQo,e,t.rejectImport)(r("contextSpawn"),r("contextRelease"),r("contextList"),r("contextView"),r("contextNames"),r("contextResult"),r("contextTail"),r("contextLog"));if(!gi())h(e,"spawnContext",R.spawnContext),h(e,"releaseContext",R.releaseContext),h(e,"listContexts",R.listContexts),h(e,"contexts",R.contexts);let m=E(VQo,e,t.rejectImport)(r("running"),r("abort"),r("toolNames"),r("hasTool"));h(e,"running",m.running),h(e,"tools",m.tools)}function H(e,t,r){return e.currentCall.run(t,()=>e.sealers.resolveDeep(r))}function K(e){if(nHo(oPt()))throw Error("The REPL tool cannot run scripts in this session: the JavaScript engine under Claude Code failed Code Mode's engine check. Run Claude Code with the repository's pinned Bun (node_modules/.bin/bun) or use a staff build.");let t=new Jdo,r=new se,o=$Qo(),i=u4({__proto__:null},{codeGeneration:{strings:!1,wasm:!1},importModuleDynamically:o}),p=ie(i,o);UQo(E("Promise.prototype",i,p.rejectImport)),E(`Promise.prototype.toString = function () {
      throw new TypeError(${_(qdo)})
    }`,i,p.rejectImport);let d=p.clone({left:0,rest:0,budget:0,deadline:0,bound:0,leftoverBound:1/0,stride:1,lastClock:0,stopped:!1,clockStops:0,budgetStopped:!1,budgetStops:0,memoryReadAt:0,memoryWasRead:!1,memoryStopped:!1,memoryStops:0}),l=Ikt.outside(t),y=()=>r.getStore()??l;de(i,d,p,y,t.isOverMemory),t.turns.onStart=(k,A)=>pe(d,k,A);let x=E(`const ${wEt} = { __proto__: null }; ${wEt}`,i,p.rejectImport),M=fe(i,p,y);ue(i,p),yCe(i,{importModuleDynamically:p.rejectImport});let R=E("globalThis",i,p.rejectImport);for(let k of Ydo(e))t.toolNames.add(k.name);let T={shared:t,vmContext:i,vmGlobal:R,steps:d,currentCall:r,base:l,current:y,sealers:p,timers:t.timers,clearAllTimers:()=>t.timers.clearAll(),endCall:(k,A)=>k.end(A),mayLeaveUnquoted:M,scriptGlobalNames:()=>Object.getOwnPropertyNames(i).filter((k)=>!m.has(k)&&!t.toolNames.has(k)),isGlobalName:(k)=>f.has(k)||t.toolNames.has(k),reached:x,unclassifiedCode:t.unclassifiedCode,verdictOrder:t.verdictOrder,scriptChecks:t.scriptChecks,carriedMarkers:t.carriedMarkers,fieldsLine:t.fieldsLine,outstanding:t.outstanding};G(T,t.toolNames);let m=new Set(Object.getOwnPropertyNames(i)),a=E('Object.getOwnPropertyNames(globalThis).join(",")',i,p.rejectImport),f=new Set(typeof a==="string"?a.split(","):m);return T}function Y(e,t,r,o,i,p,d,l,y,x,M,R,T){let m=Ikt.enter(e.shared,{tools:t,toolUseContext:r,canUseTool:o,parentMessage:i,lane:p,onProgress:d,onInnerResultCommitted:l,selfEvalId:y,onHostWait:x,stopSignal:M,scriptCheck:R,verdictPlace:T});return G(e,Object.keys(m.toolWrappers)),m}function ue(e,t){E(`'use strict';
    (() => {
      const stepInBlock = ${_(Wfo)}
      const stepInExpression = ${_(jfo)}
      const stepAfterDirectives = ${_(Gfo)}
      const onceBeforeLiteral = ${_($rn)}
      const onceBeforeAssignment = ${_(bLn)}
      const rawMarkCall = ${_(kLn)}
      // Every built-in the shim uses is read now, before any script runs. A
      // script can replace a global (Reflect, say), and a shim that read it
      // at call time would hand the replacement a built-in.
      const { apply, defineProperty } = Reflect
      const builtinToString = Function.prototype.toString
      const { replaceAll } = String.prototype
      const printing = {
        toString() {
          if (this === printing.toString) {
            return apply(builtinToString, builtinToString, [])
          }
          let text = apply(builtinToString, this, [])
          text = apply(replaceAll, text, [stepAfterDirectives, ''])
          text = apply(replaceAll, text, [rawMarkCall, '('])
          text = apply(replaceAll, text, [onceBeforeLiteral, ''])
          text = apply(replaceAll, text, [onceBeforeAssignment, ''])
          text = apply(replaceAll, text, [stepInBlock, '{'])
          return apply(replaceAll, text, [stepInExpression, '('])
        },
      }
      defineProperty(printing.toString, 'name', { value: builtinToString.name, configurable: true })
      defineProperty(printing.toString, 'length', { value: builtinToString.length, configurable: true })
      defineProperty(Function.prototype, 'toString', {
        value: printing.toString,
        writable: true,
        enumerable: false,
        configurable: true,
      })
    })()`,e,t.rejectImport)}function pe(e,t,r){q(e);let o=L.get(e);if(o!==void 0)o.owner=new WeakRef(t);if(W(e,t),r==="resume")return;e.budget=t.stepBudget,e.rest=t.stepBudget,e.budgetStopped=!1,e.left=0}var L=new WeakMap;function W(e,t){e.leftoverBound=t?.isOver===!0?iMo():1/0,L.get(e)?.start(W_e())}function X(e,t){if(t.ended)return;let r=setInterval((o)=>{try{W(o)}catch{}},M9i(),e.steps);r.unref?.(),t.whenEnded(clearInterval.bind(void 0,r))}function q(e){let t=L.get(e)?.owner?.deref();if(t!==void 0)t.clockStops+=e.clockStops,t.budgetStops+=e.budgetStops,t.memoryStops+=e.memoryStops;e.clockStops=0,e.budgetStops=0,e.memoryStops=0}function Q(e,t){return q(e.steps),{clock:t.clockStops,budget:t.budgetStops,memory:t.memoryStops}}function de(e,t,r,o,i){let p=`${J2e}Counter`,d=r.clone({isLeftover:void 0,steps:void 0,markStop:void 0,checkMemory:void 0,start:void 0});if(d.checkMemory=r.fn((l)=>i(l===!0)),d.steps=t,d.markStop=r.fn(Mza),d.isLeftover=r.fn(()=>o().isOver),h(e,p,d),E(`'use strict';
    const ${J2e} = (() => { try { return ((carried) => {
      const steps = carried.steps
      const markStop = carried.markStop
      const checkMemory = carried.checkMemory
      const BuiltinRangeError = RangeError
      const clock = Date.now
      const isLeftover = carried.isLeftover
      let leftoverDeadline = Infinity
      let leftoverSeen = false
      // markStop is the host's: whatever it throws ends in this catch and
      // never reaches script code (REVIEW.md, REPLTOOL-07). The stop,
      // unmarked, is still thrown.
      const stop = (message) => {
        const error = new BuiltinRangeError(message)
        try { markStop(error) } catch {}
        return error
      }
      // isLeftover is the host's too. A check that throws stops nothing.
      const runsForLeftover = () => {
        try { return isLeftover() === true } catch { return false }
      }
      carried.start = (boundMs) => {
        const now = clock()
        leftoverDeadline = now + steps.leftoverBound
        leftoverSeen = false
        steps.bound = boundMs
        steps.deadline = now + boundMs
        steps.lastClock = now
        steps.stride = 1
        steps.stopped = false
        steps.memoryReadAt = now
        steps.memoryWasRead = false
        steps.memoryStopped = false
      }
      // checkMemory is the host's too. A check that throws stops nothing.
      const isOverMemory = () => {
        let isOver = false
        try {
          isOver = checkMemory(!steps.memoryWasRead) === true
          steps.memoryWasRead = true
        } catch {}
        steps.memoryReadAt = clock() + ${rMo}
        return isOver
      }
      const clockStop = (ms) =>
        stop(
          'REPL: a turn ran past ' + ms + ' ms, its wall clock, and ' +
            "was stopped. A turn is the code that runs from the script's start, " +
            "a tool call's result or a timer's firing until the next tool call's " +
            'result or timer. Slow built-in calls, such as a regular expression ' +
            'match over a long input, use that time up: give such calls less to ' +
            'do, or await a tool call or a timer between them.',
        )
      // Steps are handed out a stride at a time: left counts the current stride
      // down, rest is the budget not yet handed out. Only the step that ends a
      // stride gets here, to read the clock; that step is not counted yet.
      const nextStride = () => {
        if (steps.rest <= 0) {
          steps.left = 0
          if (!steps.budgetStopped) {
            steps.budgetStopped = true
            steps.budgetStops++
          }
          throw stop(
            'REPL: a turn ran ' + steps.budget + ' steps, its budget (a step is ' +
              'one pass through a loop or one call of a function), and was ' +
              "stopped. A turn is the code that runs from the script's start, a " +
              "tool call's result or a timer's firing until the next tool call's " +
              'result or timer. End the loop, or await a tool call or a timer in it.',
          )
        }
        const now = clock()
        // The shorter clock stops only the code of an entry that is over. It
        // runs twice, because a live script may have used up the first period.
        if (now > leftoverDeadline && runsForLeftover()) {
          if (leftoverSeen) {
            steps.left = 0
            throw stop(${_(JQo)})
          }
          leftoverSeen = true
          leftoverDeadline = now + steps.leftoverBound
        }
        if (now > steps.deadline) {
          steps.left = 0
          if (!steps.stopped) {
            steps.stopped = true
            steps.clockStops++
          }
          throw clockStop(steps.bound)
        }
        if (steps.memoryStopped || (now >= steps.memoryReadAt && isOverMemory())) {
          steps.left = 0
          if (!steps.memoryStopped) {
            steps.memoryStopped = true
            steps.memoryStops++
          }
          throw stop(${_(KQo())})
        }
        const stride =
          now - steps.lastClock >= ${nor}
            ? 1
            : steps.stride < ${zfo}
              ? steps.stride * 2
              : ${zfo}
        steps.lastClock = now
        steps.stride = stride
        const take = stride < steps.rest ? stride : steps.rest
        steps.rest -= take
        steps.left = take - 1
      }
      return () => {
        if (--steps.left < 0) {
          nextStride()
        }
      }
    })(globalThis.${p}) } finally { delete globalThis.${p} } })();`,e,r.rejectImport),d.start===void 0)throw Error("REPL: internal error: the step counter did not set up its clock (installStepBudget). This is a fault in the REPL tool, not in the script.");L.set(t,{start:d.start,owner:void 0})}function fe(e,t,r){let o=E(`'use strict';
    const ${Frn} = (() => {
      const { apply, getOwnPropertyDescriptor } = Reflect
      const { get, set } = WeakMap.prototype
      const written = new WeakMap()
      const mark = (literal) => {
        apply(set, written, [literal, getOwnPropertyDescriptor(literal, 'raw')])
        return literal
      }
      mark.checkWith = (isOff) => (value) => {
        const marked = apply(get, written, [value])
        const current = marked && getOwnPropertyDescriptor(value, 'raw')
        return (current !== undefined && current.value === marked.value && current.get === marked.get) || isOff()
      }
      return mark
    })();
    ${Frn}.checkWith`,e,t.rejectImport);if(typeof o!=="function")throw Error("REPL: internal error: the raw mark did not set up its check (installRawMark). This is a fault in the REPL tool, not in the script.");return o(J(t,r,"rawCheckIsOff"))}function Z(e,t){let r=W_e();W(t.steps);try{return e.runInContext(t.vmContext,{timeout:r})}catch(o){if(UM(o)&&b(o)==="ERR_SCRIPT_EXECUTION_TIMEOUT"){let i=Error(`REPL: the script's synchronous run took ${r} ms, its wall clock, and was stopped. The step budget counts loops and calls, not the time one built-in call takes, such as a regular expression match over a long input; give such a call less to do.`);throw i.stack="",i}throw o}}function E(e,t,r){return F.runInContext(e,t,{importModuleDynamically:r})}import*as ee from"vm";class B{#e;constructor(e){this.#e=e}enter(e){let t=this.#e,r=Y(t,e.tools,e.toolUseContext,e.canUseTool,e.parentMessage,e.lane,e.onProgress,e.onInnerResultCommitted,e.selfEvalId,e.onHostWait,e.stopSignal,e.scriptCheck,e.verdictPlace);return r.begin(),r.endOnAbort(e.stopSignal),new te(t,r)}thrownText(e){return UM(e)?e.message:Urn(bYi(e,this.#e.sealers))}thrownWhere(e,t){return UM(e)?"":YQo(this.#e.sealers.errStack(e),t)}}class te{binding;pauseSource;#e;#n;#o;#t;constructor(e,t){this.#e=e,this.binding=t,this.pauseSource={self:t,outstanding:e.outstanding,ownTimers:()=>t.timers.size,subscribeTurns:(r)=>e.shared.turns.started.subscribe(r)}}end(e){this.binding.end(e),this.#r()?.end()}namesNotSet(){return this.#r()?.namesNotSet()??[]}isUnsetRead(e){return this.#r()?.isUnsetRead(e)===!0}#r(){let e=this.#t;if(e!==void 0){let t=z(this.#e.reached,String(e.slot));if(typeof t==="number")this.#e.shared.unset.reach(e.slot,t)}return e}stops(){return Q(this.#e,this.binding)}prepare(e,t){return this.#t=qQo(this.binding,e,t,this.#e.isGlobalName),this.#t.code}compile(){let e=this.#t?.code??"";this.#n=new ee.Script(e,{filename:Kqt,lineOffset:Qdo(e),importModuleDynamically:this.#e.sealers.rejectImport})}start(){let e=this.#n,t=this.#t;if(e===void 0||t===void 0)throw Error("a script starts after it is compiled");X(this.#e,this.binding),t.started=!0,this.#o=this.#e.currentCall.run(this.binding,()=>Z(e,this.#e))}settled(){return this.#e.sealers.awaitVM(this.#o).then((e)=>{if(this.#t!==void 0)this.#t.returned=!0;return H(this.#e,this.binding,zza(e))})}}function vza(e){if(!Ke()&&w("tengu_breezy_cupcake",!1)===!0){let{doTurnsWork:r}=import.meta.require("/$bunfs/root/chunk-r1z5dx05.js");if(r()){let{createRepl:o}=import.meta.require("/$bunfs/root/chunk-jsyn59wr.js");return o(e)}}return K(e)}function HQo(e){return!(("isLost"in e)&&e.isLost)}function Tza(e){return"runs"in e?e.runs:new B(e)}
export{vza,HQo,Tza};
