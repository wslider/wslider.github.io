export async function onRequestPost(context) {
  const { request, env } = context;
  const body = await request.json();
  const passcode = body.passcode;

  if (passcode !== env.SYSTEM_PASSCODE) {
    return new Response(JSON.stringify({ success: false }), { status: 401 });
  }

  const { results } = await env.DB.prepare(
    "SELECT contacts_id, name FROM contacts ORDER BY name ASC"
  ).all();

  return new Response(JSON.stringify({ success: true, contacts: results }), {
    headers: { "Content-Type": "application/json" }
  });
}