# HANDOFF

**Last updated:** 2026-12-18, Claude Code. Task: moved the game to the owner's site; only the GoatCounter history merge is left.
Full project state lives in `docs/STATUS.md`.

## Where things stand
- Live at https://www.amunozo.com/petanque/ (v0.6.0). `petanque.amunozo.com` redirects there.
- Google rejected Play production access; the owner is not investing more time in the game. Keep it running, no new features unless asked.
- Check: `npm run typecheck && npx vitest run` -> 433 passed, 3 skipped (2026-12-18). On a busy machine the heavy AI/room tests can hit
  their 5 s timeout; rerun before suspecting the code.

## Last changes
- b62864f: new address everywhere (invites, manifest, privacy page, docs), server accepts both origins, statistics go to GoatCounter
  site `amunozo` with the `/petanque/` and `petanque-` prefixes. Custom domain removed from this repo.
- New repo `amunozo/petanque-old-domain` (local copy: `../petanque-old-domain`) serves the redirect. Misc page of `amunozo.github.io` updated.
- Verified live in a browser: redirect, page count, room creation, WebSocket, Misc links.

## Next steps
1. Owner exports JSON from both GoatCounter sites (`amunozo-petanque`, `amunozo`). Then
   `python3 scripts/merge-goatcounter.py PETANQUE.zip AMUNOZO.zip OUT.zip`, import OUT.zip into a throwaway GoatCounter site first, compare
   totals, then import into `amunozo` once, without "Clear all existing pageviews". The import itself is untested.
2. After the merge: delete `scripts/merge-goatcounter.py` and, once totals match, the owner can delete the `amunozo-petanque` site.

## Watch out
- Never add a `CNAME` here, and don't push `main` or `ccr-*` branches made before b62864f: they redeploy the old build and domain.
- Keep the `petanque-old-domain` repo and its `sw.js`: they move returning players off the old offline copy.
- Commits that only touch docs: add `[skip ci]`, otherwise the site redeploys.
- Derborence models are excluded from the PWA precache (`vite.config.ts`). `--quick` art bakes are noisy: finish with a full bake.
- Keep the existing Alps art; the owner rejected the mountain/boulder/spruce polish.
