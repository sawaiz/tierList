# AI Founder Tier List — Multiplayer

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

To share beyond your network, tunnel it, e.g. `ngrok http 3000` or
`cloudflared tunnel --url http://localhost:3000`.

## Notes

- Drag and drop uses HTML5 DnD — works in desktop browsers; touch devices are
  not supported.
- Delete `state.json` to reset the board.
- Change the port with `PORT=8080 python3 server.py`.
