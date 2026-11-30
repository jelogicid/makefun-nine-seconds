// Entry for make.fun's "Nine seconds before the deadline" bounty.
//
// The entry is the post itself; this program only hands the gate its address.
// It reads POST.json from the repository root, checks that it names a post on
// X, and copies it to the gate's output directory.
//
// Node 22, standard library only. No network, no wall clock, no file read
// outside the repository, so two runs write exactly the same bytes.

import { copyFileSync, mkdirSync, readFileSync } from 'node:fs';
import { join } from 'node:path';

// https://x.com/<handle>/status/<id>, the same on twitter.com, with an optional
// www. or mobile. prefix, or the /i/web/status/<id> form the rules also read.
// A query or fragment after the address is read past.
const POST_URL =
  /^https?:\/\/(?:www\.|mobile\.)?(?:x|twitter)\.com\/(?:[A-Za-z0-9_]{1,15}\/status|[a-z]+\/web\/status)\/(\d{1,25})\/?(?:[?#].*)?$/;

const BOT_DIR = process.env.MAKEFUN_BOT_DIR ?? '/bot';
const OUTPUT_DIR = process.env.MAKEFUN_OUTPUT_DIR ?? '/output';

function fail(reason: string): never {
  console.error(`POST.json rejected: ${reason}`);
  process.exit(1);
}

// The value of the BOT_DIR variable is a path, never code: nothing here is
// evaluated, imported or run from it.
mkdirSync(OUTPUT_DIR, { recursive: true });

let raw: string;
try {
  raw = readFileSync(join(BOT_DIR, 'POST.json'), 'utf8');
} catch (err) {
  fail(`cannot read POST.json from ${BOT_DIR}: ${(err as Error).message}`);
}

let parsed: unknown;
try {
  parsed = JSON.parse(raw);
} catch (err) {
  fail(`not JSON: ${(err as Error).message}`);
}

if (typeof parsed !== 'object' || parsed === null || Array.isArray(parsed)) {
  fail('not a JSON object');
}

const url = (parsed as { url?: unknown }).url;
if (typeof url !== 'string') {
  fail('url is not a string');
}

const match = POST_URL.exec(url);
if (!match) {
  fail(`url is not an X post address: ${url}`);
}

console.error(`post id ${match[1]} accepted`);

try {
  copyFileSync(join(BOT_DIR, 'POST.json'), join(OUTPUT_DIR, 'POST.json'));
} catch (err) {
  fail(`cannot copy POST.json to ${OUTPUT_DIR}: ${(err as Error).message}`);
}
