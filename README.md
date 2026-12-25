# Solar Works Michigan website

Live site: https://solarworksmichigan.com

The whole site lives in `index.html`. The other `.html` files are copies of it, one per page address, each with its own title and share preview.

To change the site: edit `index.html`, run `python3 make_pages.py`, then commit everything. Cloudflare needs no build step.

Cloudflare Pages settings:
- Framework preset: None
- Build command: (leave empty)
- Build output directory: /

Contact form: `functions/api/contact.js` runs on Cloudflare Pages and emails each message to Jamie.
It needs two values under Settings > Variables and Secrets: `EMAIL_API_TOKEN` (secret, "Email Sending: Edit"
permission) and `ACCOUNT_ID`. The domain must be set up in Email Sending. Redeploy after changing them.
Until then the form tells visitors to call or text.
