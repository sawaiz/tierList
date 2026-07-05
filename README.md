# AI Founder Tier List — Multiplayer

[![Deploy to Render](https://render.com/images/deploy-to-render-button.svg)](https://render.com/deploy?repo=https://github.com/sawaiz/tierList)

A realtime, multiplayer tier list for AI founders. Everyone who opens the page
sees the same board and watches each other's moves live.

- **Zero dependencies** — Python 3 stdlib only, no npm, no pip installs.
- **Realtime** — Server-Sent Events push every move to all connected clients instantly.
- **Presence** — see who's online (click your own chip to rename yourself).
- **Activity feed** — "Swift Otter moved Elon Musk to F tier" toasts.
- **Persistent** — board state is saved to `state.json`, so it survives restarts.

## Run it

```sh
python3 server.py
```

Then open http://localhost:3000. Anyone on your network can join at
`http://<your-lan-ip>:3000` (find yours with `ipconfig getifaddr en0`).

To share beyond your network, tunnel it (`ngrok http 3000`) — or deploy it
with the button above: sign in to [Render](https://render.com) with GitHub,
and it hosts the server for free (the free tier sleeps after 15 min idle and
takes ~30s to wake). Note the free tier's disk is ephemeral, so `state.json`
resets when the service redeploys or wakes from sleep.

## Notes

- Drag and drop uses HTML5 DnD — works in desktop browsers; touch devices are
  not supported.
- Delete `state.json` to reset the board.
- Change the port with `PORT=8080 python3 server.py`.
