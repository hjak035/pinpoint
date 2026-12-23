// Allow the other copies of the site (GitHub Pages, a local server) to use the
// same API, and answer the preflight.
export const onRequestOptions = () => new Response(null, {
  status: 204,
  headers: {
    'access-control-allow-origin': '*',
    'access-control-allow-methods': 'GET, POST, OPTIONS',
    'access-control-allow-headers': 'content-type',
    'access-control-max-age': '86400'
  }
});
export async function onRequest(context) {
  const res = await context.next();
  if (new URL(context.request.url).pathname.startsWith('/api/')) {
    res.headers.set('access-control-allow-origin', '*');
  }
  return res;
}
