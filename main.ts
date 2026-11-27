// A news-image-daily entry (Node 22, standard library only): its image is
// the entry.png beside this file, and the program validates it against
// the gate's limits and copies it to the output directory as entry.png.
// The gate takes a whole PNG or JPEG of at most 1 MiB and 1024 by 1024
// pixels, and the judge sees exactly the bytes copied.
//
// Outside the grader's container, MAKEFUN_OUTPUT_DIR stands in for
// /output:
//   mkdir -p out && MAKEFUN_OUTPUT_DIR=out node main.ts

import { copyFileSync, mkdirSync, readFileSync, statSync } from 'node:fs';
import { join } from 'node:path';

const MAX_BYTES = 1_048_576;
const MAX_SIDE = 1024;
const PNG_MAGIC = Buffer.from([0x89, 0x50, 0x4e, 0x47, 0x0d, 0x0a, 0x1a, 0x0a]);
const JPEG_MAGIC = Buffer.from([0xff, 0xd8, 0xff]);

function fail(message: string): never {
  throw new Error(`entry.png rejected: ${message}`);
}

function pngDimensions(buf: Buffer): [number, number] {
  // IHDR: width and height are big-endian uint32 at offsets 16 and 20.
  if (buf.length < 24 || buf.toString('ascii', 12, 16) !== 'IHDR') {
    fail('PNG header is not a valid IHDR chunk');
  }
  return [buf.readUInt32BE(16), buf.readUInt32BE(20)];
}

function jpegDimensions(buf: Buffer): [number, number] {
  // Walk JPEG segments until a Start Of Frame marker gives dimensions.
  let i = 2;
  while (i + 9 < buf.length) {
    if (buf[i] !== 0xff) fail('JPEG segment marker expected');
    const marker = buf[i + 1];
    if (marker >= 0xc0 && marker <= 0xcf && marker !== 0xc4 && marker !== 0xc8 && marker !== 0xcc) {
      return [buf.readUInt16BE(i + 7), buf.readUInt16BE(i + 5)];
    }
    const len = buf.readUInt16BE(i + 2);
    if (len < 2) fail('JPEG segment length out of range');
    i += 2 + len;
  }
  fail('no JPEG Start Of Frame marker found');
}

function validate(buf: Buffer): void {
  if (buf.length > MAX_BYTES) {
    fail(`file is ${buf.length} bytes, over the 1 MiB limit`);
  }
  let dims: [number, number];
  if (buf.subarray(0, 8).equals(PNG_MAGIC)) {
    dims = pngDimensions(buf);
  } else if (buf.subarray(0, 3).equals(JPEG_MAGIC)) {
    dims = jpegDimensions(buf);
  } else {
    fail('not a PNG or JPEG by its first bytes');
  }
  const [w, h] = dims;
  if (w > MAX_SIDE || h > MAX_SIDE) {
    fail(`image is ${w}x${h}, over the 1024x1024 limit`);
  }
}

const src = new URL('./entry.png', import.meta.url);
const buf = readFileSync(src);
validate(buf);

const outDir = process.env.MAKEFUN_OUTPUT_DIR ?? '/output';
mkdirSync(outDir, { recursive: true });
copyFileSync(src, join(outDir, 'entry.png'));

// Read back what was written and confirm it is byte-identical: the
// program runs twice and both runs must write the same bytes.
const written = readFileSync(join(outDir, 'entry.png'));
if (!written.equals(buf)) {
  fail('written file differs from entry.png');
}
if (statSync(join(outDir, 'entry.png')).size !== buf.length) {
  fail('written file size differs from entry.png');
}
console.log(`entry.png OK: ${buf.length} bytes, copied to ${outDir}`);
