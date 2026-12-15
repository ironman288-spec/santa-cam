/**
 * Santa Cam rotation Worker.
 *
 * GET /next?o=<ornament tag>&n=<variant count>[&peek=1]
 *   -> { "index": 0..n-1, "tag": "<tag>", "n": <n> }
 *
 * Keeps one round-robin counter per ornament tag in a SQLite-backed Durable
 * Object (one object per tag). Each call returns the next index, cycling
 * 0, 1, ..., n-1, 0, ... so consecutive scans of the same ornament never get
 * the same variant (when n > 1), no matter which phone scans it.
 *
 * peek=1 returns the index the next call would get without advancing the
 * counter. The page uses it for ?dry=1 previews.
 *
 * Privacy: nothing about the visitor is read or stored. No IP address,
 * headers, cookies, or user agent are looked at. The only stored data is
 * the counter per ornament tag.
 */

import { DurableObject } from "cloudflare:workers";

const ALLOWED_ORIGIN = "https://ironman288-spec.github.io";
const TAG_RE = /^[a-z0-9][a-z0-9-]{0,31}$/;
const MAX_VARIANTS = 10;

export class OrnamentCounter extends DurableObject {
  /**
   * Advance (unless peek) and return the index for this scan.
   * Durable Object requests are processed one at a time, so two scans that
   * arrive together still get different consecutive indexes.
   */
  async next(n, peek) {
    const stored = await this.ctx.storage.get("next");
    const cursor = Number.isInteger(stored) ? stored : 0;
    const index = ((cursor % n) + n) % n;
    if (!peek) {
      await this.ctx.storage.put("next", (index + 1) % n);
    }
    return index;
  }
}

function corsHeaders(request) {
  const origin = request.headers.get("Origin");
  const headers = {
    "Vary": "Origin",
    "Cache-Control": "no-store",
  };
  // Only the Santa Cam Pages site gets CORS access. Direct visits (no Origin)
  // still work, which is handy for testing the URL in a browser.
  if (origin === ALLOWED_ORIGIN) {
    headers["Access-Control-Allow-Origin"] = ALLOWED_ORIGIN;
    headers["Access-Control-Allow-Methods"] = "GET, OPTIONS";
    headers["Access-Control-Max-Age"] = "86400";
  }
  return headers;
}

function json(request, body, status = 200) {
  return new Response(JSON.stringify(body), {
    status,
    headers: { ...corsHeaders(request), "Content-Type": "application/json; charset=utf-8" },
  });
}

export default {
  async fetch(request, env) {
    const url = new URL(request.url);

    if (request.method === "OPTIONS") {
      return new Response(null, { status: 204, headers: corsHeaders(request) });
    }
    if (request.method !== "GET") {
      return json(request, { error: "method not allowed" }, 405);
    }
    if (url.pathname === "/" || url.pathname === "/health") {
      return json(request, { ok: true, service: "santa-cam-rotation" });
    }
    if (url.pathname !== "/next") {
      return json(request, { error: "not found" }, 404);
    }

    const tag = (url.searchParams.get("o") || "").trim().toLowerCase();
    if (!TAG_RE.test(tag)) {
      return json(request, { error: "invalid ornament tag" }, 400);
    }
    const nRaw = url.searchParams.get("n") || "3";
    if (!/^\d{1,2}$/.test(nRaw)) {
      return json(request, { error: "invalid variant count" }, 400);
    }
    const n = Number(nRaw);
    if (n < 1 || n > MAX_VARIANTS) {
      return json(request, { error: "invalid variant count" }, 400);
    }
    const peek = url.searchParams.get("peek") === "1";

    const stub = env.ORNAMENT_COUNTER.get(env.ORNAMENT_COUNTER.idFromName(tag));
    const index = await stub.next(n, peek);
    return json(request, { index, tag, n });
  },
};
