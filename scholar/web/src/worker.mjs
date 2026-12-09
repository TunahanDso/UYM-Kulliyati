const BOOK_PATH = /^\/api\/v1\/books(?:\/UYM-\d{3}\/pdf)?$/;
export default {
  async fetch(request, env) {
    const url = new URL(request.url);
    if (!url.pathname.startsWith("/api/")) return env.ASSETS.fetch(request);
    const fail = (status, error) => Response.json({error}, {status, headers: {"Cache-Control":"no-store","X-Content-Type-Options":"nosniff"}});
    if (!BOOK_PATH.test(url.pathname) || url.search) return fail(404,"not_found");
    if (!["GET","HEAD"].includes(request.method)) return fail(405,"method_not_allowed");
    if (!env.SCHOLAR_API) return fail(503,"service_not_configured");
    const headers = new Headers();
    for (const key of ["Authorization","Range","If-Range"]) {
      const value = request.headers.get(key);
      if (value !== null) headers.set(key,value);
    }
    try {
      const upstream = await env.SCHOLAR_API.fetch(new Request("https://scholar.internal"+url.pathname.slice(4), {
        method:request.method, headers, redirect:"manual"
      }));
      if (upstream.status >= 300 && upstream.status < 400) return fail(502,"unexpected_redirect");
      const responseHeaders = new Headers(upstream.headers);
      responseHeaders.set("Cache-Control","private, no-store");
      responseHeaders.set("X-Content-Type-Options","nosniff");
      responseHeaders.delete("Set-Cookie");
      return new Response(upstream.body,{status:upstream.status,headers:responseHeaders});
    } catch {
      return fail(503,"service_unavailable");
    }
  }
};
