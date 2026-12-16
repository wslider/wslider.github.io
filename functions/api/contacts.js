// functions/api/contacts.js
export async function onRequestPost(context) {
  const { request, env } = context;

  try {
    const body = await request.json();
    const passcode = body.passcode;

    if (passcode !== env.SYSTEM_PASSCODE) {
      return new Response(JSON.stringify({ success: false, error: "Invalid passcode" }), {
        status: 401,
        headers: { "Content-Type": "application/json" },
      });
    }

    const { results } = await env.DB.prepare(
      "SELECT contacts_id, name FROM contacts ORDER BY name ASC"
    ).all();

    return new Response(JSON.stringify({ success: true, contacts: results || [] }), {
      headers: { "Content-Type": "application/json" },
    });
  } catch (err) {
    console.error(err);
    return new Response(
      JSON.stringify({ success: false, error: err.message || "Server error" }),
      {
        status: 500,
        headers: { "Content-Type": "application/json" },
      }
    );
  }
}