// Half-Baked, Fully Proud — Robot Bake Bread v2 entry.
// The entry image lives beside this file as artwork.jpg (1024x1024 JPEG);
// this program writes it to /output/entry.png for the scorer and judge.
import { readFileSync, writeFileSync, mkdirSync } from "node:fs";
import { dirname, join } from "node:path";
import { fileURLToPath } from "node:url";

const here = dirname(fileURLToPath(import.meta.url));
const image = readFileSync(join(here, "artwork.jpg"));

// Fail loudly instead of shipping an entry the scorer would mark invalid:
// the rules require a whole PNG or JPEG of at most 1 MiB.
const MAX_BYTES = 1_048_576;
if (image.length > MAX_BYTES) {
  throw new Error(`artwork.jpg is ${image.length} bytes, over the 1 MiB cap`);
}
if (image[0] !== 0xff || image[1] !== 0xd8) {
  throw new Error("artwork.jpg does not start with the JPEG magic bytes");
}

mkdirSync("/output", { recursive: true });
writeFileSync("/output/entry.png", image);
console.log(`entry.png written: ${image.length} bytes`);
