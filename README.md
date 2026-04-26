# maigret-web

[Maigret](https://github.com/soxoj/maigret) OSINT username search, deployed as a web service on [Railway](https://railway.com).

## What this is

A thin wrapper repo that:

1. Pulls Maigret from PyPI in a Docker container
2. Launches its built-in web UI on the port Railway provides
3. Lets you run username investigations from any browser (mobile included)

No fork, no patching of upstream code — when Maigret releases new versions, just trigger a redeploy on Railway and you get the latest.

## Deploy on Railway

1. Go to [railway.com](https://railway.com) → **New Project** → **Deploy from GitHub repo**
2. Select `ohg68/maigret-web`
3. Railway auto-detects the Dockerfile. Don't change build settings.
4. First build takes ~5–10 minutes (cairo and friends are heavy)
5. Once deployed, go to **Settings → Networking → Generate Domain**
6. Open the generated URL — that's your Maigret web UI

## Usage

Open the URL → enter a username → wait → download the HTML/PDF report or browse the graph view.

## Security note

The Railway URL is **public by default**. Anyone who finds it can run searches at your expense (CPU/bandwidth). Options:

- **Keep the URL private.** Don't share it. Lowest friction.
- **Add Cloudflare Access** in front (free tier allows up to 50 users). Recommended if you want to share with a small team.
- **Add HTTP Basic Auth.** Requires modifying the Dockerfile to put `nginx` or `caddy` in front of Maigret. More work.

## Credit

All credit to [@soxoj](https://github.com/soxoj) and the Maigret project. This repo only contains a Dockerfile and Railway config.

## License

MIT (matches Maigret's license).
