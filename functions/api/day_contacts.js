// functions/api/day_contacts.js

export async function onRequestPost(context) {
  const { request, env } = context;

  try {
    const form = await request.formData();
    const passcode = form.get("passcode");

    if (passcode !== env.SYSTEM_PASSCODE) {
      return new Response("Invalid passcode", { status: 401 });
    }

    const date = form.get("date");
    if (!date) {
      return new Response("<p>Missing date</p>", {
        status: 400,
        headers: { "Content-Type": "text/html" },
      });
    }

    const contactIds = form.getAll("contact_id");
    const methods = form.getAll("method");
    const notesList = form.getAll("notes");

    // Clear existing contacts for this date
    await env.DB.prepare("DELETE FROM day_contacts WHERE date = ?")
      .bind(date)
      .run();

    let saved = 0;
    for (let i = 0; i < contactIds.length; i++) {
      const contactId = contactIds[i];
      if (!contactId) continue;

      await env.DB.prepare(`
        INSERT INTO day_contacts (date, contact_id, method, notes)
        VALUES (?, ?, ?, ?)
      `).bind(date, contactId, methods[i] || null, notesList[i] || null).run();

      saved++;
    }

    return new Response(`<p>Saved ${saved} contact(s) for ${date}</p>`, {
      headers: { "Content-Type": "text/html" },
    });
  } catch (err) {
    console.error(err);
    return new Response(
      `<p>Error: ${err.message || "Unknown error"}</p>`,
      {
        status: 500,
        headers: { "Content-Type": "text/html" },
      }
    );
  }
}