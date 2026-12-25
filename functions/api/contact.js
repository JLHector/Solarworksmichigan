// Receives the contact form and emails it to Jamie through Cloudflare Email Sending.
//
// Set these in Cloudflare Pages > Settings > Variables and Secrets:
//   EMAIL_API_TOKEN  (secret) API token with the "Email Sending: Edit" account permission
//   ACCOUNT_ID       Cloudflare account ID
// Optional:
//   CONTACT_TO       where messages go; must be a verified destination address
//   CONTACT_FROM     sender; its domain must be set up in Email Sending

const LIMITS = { name: 100, email: 200, subject: 150, message: 5000 };

const reply = (status, body) =>
  new Response(JSON.stringify(body), {
    status,
    headers: { "content-type": "application/json", "cache-control": "no-store" },
  });

const clean = (value, limit) => String(value ?? "").trim().slice(0, limit);
const oneLine = (value) => value.replace(/[\r\n]+/g, " ");

export async function onRequestPost({ request, env }) {
  const origin = request.headers.get("origin");
  if (origin && origin !== new URL(request.url).origin) return reply(403, { ok: false });

  let data;
  try {
    data = await request.json();
  } catch {
    return reply(400, { ok: false });
  }
  if (!data || typeof data !== "object") return reply(400, { ok: false });

  // Hidden field that people never see. Bots fill it in, so drop those quietly.
  if (data.website) return reply(200, { ok: true });

  const name = oneLine(clean(data.name, LIMITS.name));
  const email = oneLine(clean(data.email, LIMITS.email));
  const subject = oneLine(clean(data.subject, LIMITS.subject));
  const message = clean(data.message, LIMITS.message);
  if (!name || !message || !/^[^\s@<>]+@[^\s@<>]+\.[^\s@<>]+$/.test(email)) {
    return reply(400, { ok: false });
  }

  if (!env.EMAIL_API_TOKEN || !env.ACCOUNT_ID) {
    console.error("Contact form: EMAIL_API_TOKEN or ACCOUNT_ID is not set");
    return reply(503, { ok: false });
  }

  try {
    const sent = await fetch(
      `https://api.cloudflare.com/client/v4/accounts/${env.ACCOUNT_ID}/email/sending/send`,
      {
        method: "POST",
        headers: {
          authorization: `Bearer ${env.EMAIL_API_TOKEN}`,
          "content-type": "application/json",
        },
        body: JSON.stringify({
          to: env.CONTACT_TO || "solarworksmichigan@gmail.com",
          from: env.CONTACT_FROM || "website@solarworksmichigan.com",
          reply_to: email,
          subject: `Website: ${subject || `message from ${name}`}`,
          text: `${message}\n\n--\nName: ${name}\nEmail: ${email}\nSent from the contact form on solarworksmichigan.com`,
        }),
      },
    );
    const result = await sent.json().catch(() => ({}));
    if (!sent.ok || !result.success) {
      console.error("Contact form: send failed", sent.status, JSON.stringify(result.errors ?? []));
      return reply(502, { ok: false });
    }
  } catch (error) {
    console.error("Contact form: send failed", error?.message);
    return reply(502, { ok: false });
  }
  return reply(200, { ok: true });
}
