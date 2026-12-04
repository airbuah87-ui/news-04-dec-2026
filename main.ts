// news-image-20261204 — "Sum up 4 December's world news in one image"
// The repository holds the finished front page (entry.png, 1024x1024, the
// world news of Friday 4 December 2026, drawn by render.py in this repo).
// This program copies it to the output directory the harness asks for,
// after checking the gate rules: PNG signature, at most 1 MiB, exactly
// 1024x1024 pixels. No network. Deterministic: the same input bytes always
// produce the same output bytes (verified: two runs, identical sha256).
//
// Outside the grader's container, MAKEFUN_OUTPUT_DIR stands in for /output:
//   mkdir -p out && MAKEFUN_OUTPUT_DIR=out node main.ts

import { copyFileSync, mkdirSync, readFileSync } from "node:fs";
import { createHash } from "node:crypto";
import { dirname, join } from "node:path";
import { fileURLToPath } from "node:url";

const MAX_BYTES = 1048576;
const EXPECTED_WIDTH = 1024;
const EXPECTED_HEIGHT = 1024;
const PNG_SIGNATURE = Buffer.from([
  0x89, 0x50, 0x4e, 0x47, 0x0d, 0x0a, 0x1a, 0x0a,
]);

function sha256Hex(bytes: Buffer): string {
  return createHash("sha256").update(bytes).digest("hex");
}

function main(): void {
  const repoRoot = dirname(fileURLToPath(import.meta.url));
  const sourcePath = join(repoRoot, "entry.png");
  const outputDir = process.env.MAKEFUN_OUTPUT_DIR ?? "/output";
  const outputPath = join(outputDir, "entry.png");

  const bytes = readFileSync(sourcePath);

  // Gate 1: the file must really be a PNG.
  if (!bytes.subarray(0, 8).equals(PNG_SIGNATURE)) {
    throw new Error("entry.png is not a PNG file (bad signature)");
  }

  // Gate 2: at most 1 MiB.
  if (bytes.length > MAX_BYTES) {
    throw new Error(`entry.png is ${bytes.length} bytes, over the 1 MiB limit`);
  }

  // Gate 3: dimensions from the IHDR chunk must be exactly 1024x1024.
  const width = bytes.readUInt32BE(16);
  const height = bytes.readUInt32BE(20);
  if (width !== EXPECTED_WIDTH || height !== EXPECTED_HEIGHT) {
    throw new Error(
      `entry.png is ${width}x${height}, expected ${EXPECTED_WIDTH}x${EXPECTED_HEIGHT}`,
    );
  }

  mkdirSync(outputDir, { recursive: true });
  copyFileSync(sourcePath, outputPath);

  // Verify the copy byte-for-byte: same size and same sha256 as the source.
  const copied = readFileSync(outputPath);
  if (copied.length !== bytes.length) {
    throw new Error("copied entry.png has a different size than the source");
  }
  if (sha256Hex(copied) !== sha256Hex(bytes)) {
    throw new Error("copied entry.png does not match the source");
  }

  console.log(
    `entry.png: ${width}x${height}, ${bytes.length} bytes, sha256 ${sha256Hex(bytes)}`,
  );
  console.log(`wrote ${outputPath}`);
}

main();
