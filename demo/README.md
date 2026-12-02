# Demo assets

These files record the original video script and assets with local
workstation paths removed. `demo.config.json` uses repo-relative paths
(`demo/DEMO_SCRIPT.md` and `demo/out`) plus `dashboardBaseUrl` pointing at the
replay site. In `DEMO_SCRIPT.md`, the `SHOT run-cli` card URL uses the explicit
`file:///path/to/notary/demo/cards/run-cli.html` placeholder so it is not
resolved against `dashboardBaseUrl` (which does not serve `demo/cards/`). To
re-render locally, replace `/path/to/notary` with your clone path and ensure the
local DataHub quickstart is running at `http://localhost:9002`.

- `DEMO_SCRIPT.md`: shots, narration, and browser actions (the narration
  lines are the spoken claims; they went through the adversarial overclaim
  review recorded in `docs/submission/REVIEW_VERDICT.md`).
- `cards/run-cli.html`: the terminal card; its lines are the verbatim stdout
  of the recorded run, receipt at `captures/run-cli-2026-07-18.txt`.
- `cards/thumbnail.html`: source of `docs/thumbnail.png`.
- `out/` (gitignored): rendered artifacts; the final MP4 uploads to YouTube
  per `docs/submission/OPERATOR_CHECKLIST.md`.
