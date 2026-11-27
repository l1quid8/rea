// Minimal asar reader: header parse, tree walk, per-file extract. No deps.
import { open } from 'node:fs/promises';

export async function openAsar(path) {
  const fh = await open(path, 'r');
  const buf = Buffer.alloc(16);
  await fh.read(buf, 0, 16, 0);
  const headerPickleSize = buf.readUInt32LE(4);
  const jsonSize = buf.readUInt32LE(12);
  const headerBuf = Buffer.alloc(headerPickleSize);
  await fh.read(headerBuf, 0, headerPickleSize, 8);
  const json = JSON.parse(headerBuf.subarray(8, 8 + jsonSize).toString('utf8'));
  const dataOffset = 8 + headerPickleSize;
  return { fh, json, dataOffset };
}

export async function readFileFromAsar(a, name) {
  const parts = name.split('/').filter(Boolean);
  let node = a.json;
  for (const p of parts) {
    if (!node.files || !node.files[p]) return null;
    node = node.files[p];
  }
  if (!node || node.files) return null;
  const size = Number(node.size || 0);
  const b = Buffer.alloc(size);
  await a.fh.read(b, 0, size, a.dataOffset + Number(node.offset));
  return { data: b, node };
}

export function* walk(node, prefix = '') {
  if (node.files) {
    yield* [];
    for (const [k, v] of Object.entries(node.files)) yield* walk(v, prefix + '/' + k);
  } else {
    yield { path: prefix, size: Number(node.size || 0), unpacked: !!node.unpacked, executable: !!node.executable };
  }
}
