// GoldStreetVN — Worker nhỏ đứng trước file tĩnh, chỉ chạy cho /api/* (xem wrangler.jsonc: run_worker_first)
// POST /api/xem {slug}  -> cộng 1 lượt đọc cho bài /tin/<slug>/ (khoá KV mỗi ngày: d:YYYY-MM-DD = {slug: số})
// GET  /api/pho-bien[?n=20] -> 5 (hoặc n ≤ 20) bài nhiều lượt đọc nhất 7 ngày qua (giờ VN), cache 5 phút
const SLUG = /^[a-z0-9-]{3,120}$/;
const BOT = /bot|crawl|spider|slurp|preview|headless|lighthouse|pagespeed|curl|wget|python|httpclient|axios|node-fetch|go-http|java\/|facebookexternalhit|embedly|monitor/i;
const ngayVN = (lui = 0) => new Date(Date.now() + 7 * 3600e3 - lui * 86400e3).toISOString().slice(0, 10);
const json = (o, s = 200, h = {}) => new Response(JSON.stringify(o), { status: s, headers: { "content-type": "application/json; charset=utf-8", ...h } });

async function xem(req, env) {
  const ua = req.headers.get("user-agent") || "";
  if (!ua || BOT.test(ua)) return new Response(null, { status: 204 });
  let slug = "";
  try { slug = String((JSON.parse(await req.text()) || {}).slug || ""); } catch { return json({ loi: "json" }, 400); }
  if (!SLUG.test(slug)) return json({ loi: "slug" }, 400);
  // chỉ đếm bài có thật
  const co = await env.ASSETS.fetch(new Request(new URL(`/tin/${slug}/`, req.url), { method: "HEAD" }));
  if (!co.ok) return json({ loi: "khong co bai" }, 404);
  const k = "d:" + ngayVN();
  try {
    const m = (await env.XEM.get(k, "json")) || {};
    m[slug] = (m[slug] || 0) + 1;
    await env.XEM.put(k, JSON.stringify(m), { expirationTtl: 40 * 86400 });
  } catch (e) { return new Response(null, { status: 202 }); } // vượt hạn mức ghi KV: bỏ qua lượt này
  return new Response(null, { status: 204 });
}

async function phoBien(req, env, ctx) {
  // ?n=20 cho trang /tin/pho-bien/ (mặc định 5 cho ô cột phải), tối đa 20
  const n = Math.min(20, Math.max(1, parseInt(new URL(req.url).searchParams.get("n") || "5", 10) || 5));
  const cache = caches.default, key = new Request(new URL("/api/pho-bien?n=" + n, req.url).toString());
  const c = await cache.match(key);
  if (c) return c;
  const days = await Promise.all([...Array(7).keys()].map(i => env.XEM.get("d:" + ngayVN(i), "json")));
  const tong = {};
  for (const m of days) if (m) for (const [s, n] of Object.entries(m)) tong[s] = (tong[s] || 0) + n;
  const bai = Object.entries(tong).sort((a, b) => b[1] - a[1]).slice(0, n).map(([slug, xem]) => ({ slug, xem }));
  const res = json({ tu: ngayVN(6), den: ngayVN(), bai }, 200, { "cache-control": "public, max-age=300" });
  ctx.waitUntil(cache.put(key, res.clone()));
  return res;
}

export default {
  async fetch(req, env, ctx) {
    const u = new URL(req.url);
    if (u.pathname === "/api/xem" && req.method === "POST") return xem(req, env);
    if (u.pathname === "/api/pho-bien" && (req.method === "GET" || req.method === "HEAD")) return phoBien(req, env, ctx);
    if (u.pathname.startsWith("/api/")) return json({ loi: "khong tim thay" }, 404);
    return env.ASSETS.fetch(req);
  },
};
