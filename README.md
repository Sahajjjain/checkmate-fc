# CHECKMATE FC — EGO Arena 5.0

A deterministic, chess-inspired 7v7 tactical football browser game. Mobile touch and desktop mouse/keyboard controls. No login required for private matches or public quick matchmaking. No dependencies required beyond Node.js 22+ for the multiplayer server.

## Play locally

Open `index.html` in a browser for solo AI or local two-player. For multiplayer, use a terminal in this folder:

```sh
npm run build
npm test
npm start
```

Visit http://localhost:8080. On another device on the same network, open the network URL printed by the server. If Windows Firewall asks, allow private network access. Internet multiplayer requires a public host (below).

## EGO Arena features

An original electric-blue anime-sports-inspired visual design (not an official Blue Lock product). Enter a display name before starting; local versus supports a separate name for each player. Online opponents receive the same names from the server. Display names are limited to 24 Unicode code points, control characters are removed, and names are rendered as text. Duplicate names are allowed. Invite links contain the room code, never the private player token; opening an invite pre-fills the room and changes the main action to Join match. No sign-up is required.

## Rules in 60 seconds

- The blue side attacks the upper goal; the pink side attacks the lower goal. Select your piece, then a highlighted square (move/dribble), blue-ringed teammate (pass), red-ringed ball carrier (tackle), or illuminated goal (shoot).
- Each team has two actions per turn, each from a different piece. End early if useful. Each side can activate Overdrive for one extra action once per match.
- Pieces follow chess-inspired patterns. Sliding pieces are range-limited; only the Trickster jumps. A tackle swaps positions and takes possession. Through balls can be intercepted by either side by landing on the loose ball.
- A shot is available only when a clear, in-range physical lane exists. All players can obstruct it. The ball uses swept-disc collision geometry and a rolling-friction animation; there is no random shooting probability. This is a tactical simulation, not a full real-time football physics engine.
- There is no fixed move limit. First to the selected 2, 3 or 5 goals wins. Three identical turn-start positions (including score, ball, team to act and remaining Overdrive) draw the match. Resignation loses. Online matches have a 90-second per-team-turn clock; time expiry forfeits. Local and AI matches have no clock. Quick matches use first to 3 and a random kickoff.
- The guided first match, three AI difficulties, tactical coach (solo only), replay and local career progression are built in. An AI web worker keeps the interface responsive where supported; synchronous fallback remains available.

## Publish a public website from GitHub (recommended)

1. Make a new public repository named `checkmate-fc` at https://github.com/new. Leave README, .gitignore and license options unchecked if using the commands below.
2. Extract the ZIP. Open the extracted folder (where `package.json` is located) in VS Code. Open a terminal and run:

```sh
git init
git add .
git commit -m "Launch Checkmate FC EGO Arena"
git branch -M main
git remote add origin https://github.com/YOUR-USERNAME/checkmate-fc.git
git push -u origin main
```

Replace YOUR-USERNAME with your GitHub username. Alternatively, in GitHub, choose **Add file → Upload files**, upload the extracted contents (not the ZIP), and commit. Include `package.json`, `engine.js`, `start-server.js`, `build.js`, `ui.html`, `ui.js`, `index.html`, `render.yaml`, and test files at the repository root.

3. Sign into https://dashboard.render.com/ and choose **New → Web Service**. Connect the GitHub repository. Set Runtime to Node, Build Command to `npm run build`, Start Command to `npm start`, and choose the instance plan you want. Free is suitable for initial testing if offered. Do not choose Static Site. The included `render.yaml` also supports a Blueprint deployment. The server automatically reads the host's `PORT` and listens on `0.0.0.0`; `/health` is the health check.
4. Deploy, open the actual HTTPS `.onrender.com` URL shown by Render, and share it. Two people on different networks can open the same URL and choose **Quick match → Find opponent**, or **Play a friend → Host private match → Share match invitation**. Both must use the same deployed service. An invitation opens the join screen directly; the friend enters a name and presses Join match.
5. For subsequent updates, run `git add .`, `git commit -m "Update game"`, and `git push`. If the GitHub account is connected and automatic deployment is enabled, Render can rebuild on pushes; otherwise use Manual Deploy.
6. Optional: register a domain such as `checkmate-fc.com` if available, add it under Render's Custom Domains settings, and follow Render's DNS instructions. The domain is not included and may cost money.

GitHub Pages alone can serve the standalone HTML but cannot run this Node multiplayer server. Use Render for both the frontend and backend, without CORS or separate frontend deployment.

Hosting docs: https://render.com/docs/web-services ; https://render.com/docs/free ; https://docs.github.com/en/pages/getting-started-with-github-pages/what-is-github-pages

## Competitive / operational limits

This is a playable prototype, not a guaranteed bug-free or championship-balanced game. All online moves are validated on the server with per-player private tokens, stale version checks and turn ownership. Public pairing is a simple waiting-room queue, not Elo-ranked matchmaking. A computer or a second browser can still be used to practice; anti-engine cheating, global rankings, accounts, durable records, moderation, production-scale rate limiting and comprehensive load testing are not included. A single Node instance stores rooms in memory: restart, redeploy, or sleeping free-tier hosts can lose active matches. Free hosting may have cold starts and usage limits. Private room tokens are stored in session storage; the invitation contains only a room code. No database or external API key is needed.

## Tests

`npm test` runs identity/name sanitization tests, engine fuzz tests, collision/replay checks, and actual local HTTP API tests covering private/public rooms, tokens, version checks, cancellation, resignation and timeout. Simulations are bounded for test runtime; live games are not move-capped. `browser-test.py` is an optional Playwright test using a browser-to-local-API bridge in restricted environments (not a live internet navigation test); `online_test.py` is a direct browser server test requiring unrestricted browser localhost access. Install Python Playwright and Chromium separately to run browser tests. `invite-test.py` additionally verifies sharing and invite prefill through a mocked URL and an actual local API bridge, including markup-like display names rendered as text. Browser navigation to real network origins was blocked in the test environment; real invitation navigation, session restoration, cross-network and physical-device acceptance tests remain necessary after deployment.
