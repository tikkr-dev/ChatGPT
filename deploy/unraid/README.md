# Unraid deployment

The existing Unraid Docker template owns the running container, network,
ports, restart policy, environment and appdata. The GitHub workflow builds
and checks an image and publishes it to GHCR; it does not connect to or
replace the running container.

## Update an existing ChatGPTWeb container

1. Wait for the Publish Unraid image workflow to succeed on main.
2. Make the GHCR package public if anonymous pulls are required, or configure
   registry authentication on Unraid.
3. In the existing Docker template, change only Repository to
   `ghcr.io/tikkr-dev/chatgpt:unraid` or the immutable
   `ghcr.io/tikkr-dev/chatgpt:sha-<full-commit-sha>` tag.
4. Keep the existing /config volume, user mapping, network, environment and
   ports. The image runs as UID 99/GID 100 by default; verify the existing
   template and appdata ownership agree before applying.
5. Apply when no requests or login recovery are in progress. Confirm the
   dashboard and authenticated local API respond, then verify account
   readiness separately. Do not bypass login checks or provider cooldowns.

For rollback, restore the old Repository value (for the existing local
installation: `chatgptweb:unraid-hardened-v1`). Keep that image until the
replacement is validated. Do not delete the appdata directory or regenerate
the keys. Back up configuration securely before updating.

## Security

The build uses only checked-in JavaScript; it does not fetch executable JS
at runtime. Legacy third-party Markdown-to-PNG export is disabled; genuine
ChatGPT-generated image handling is unchanged. Remote attachment fetching
defaults off in this image. Headless Firefox is installed at build time.
The image contains no account credentials or API keys. Preserve existing
network access controls and do not expose the administrator interface or
HTTP API to the public Internet. Existing environment variables take
precedence over core.env; avoid conflicting template values.

The resource and browser smoke tests run without network access. The browser
check uses a temporary writable HOME and XDG_RUNTIME_DIR, init, and 256 MiB
shared memory. It loads only synthetic local content and has no account
credentials. Neither test certifies upstream login or model availability.

## Local fallback when hosted CI cannot launch Firefox

On the existing Unraid host, use an already installed and trusted
`chatgptweb:unraid-hardened-v1` as the base. This preserves its browser,
dependencies, entrypoint and default runtime user. Only the four checked-in
resource files are overlaid. Review the source differences against the
installed version first; do not overlay an unrelated version.

Run from the reviewed checkout root:

```sh
docker image inspect chatgptweb:unraid-hardened-v1 >/dev/null &&
docker build --pull=false --network none \
  -f deploy/unraid/Dockerfile.existing-runtime \
  -t chatgptweb:unraid-candidate . &&
docker run --rm --init --network none --shm-size=256m \
  --user 99:100 \
  -v "$PWD/tests/test_local_resources.py:/tmp/test_local_resources.py:ro" \
  --entrypoint python chatgptweb:unraid-candidate /tmp/test_local_resources.py &&
docker run --rm --init --network none --shm-size=256m \
  --user 99:100 \
  -v "$PWD/deploy/unraid/smoke-firefox.py:/tmp/smoke-firefox.py:ro" \
  --entrypoint python chatgptweb:unraid-candidate /tmp/smoke-firefox.py
```

This builds and tests a candidate without touching the active container or
its appdata. A local candidate is not a GHCR release. Do not switch the
existing template until the checks pass and the source changes are reviewed.
The hosted release workflow still requires its own successful browser test.

## Candidate image from GHCR

Pushes to the maintenance branch `fix/unraid-hardened-deploy` may publish
`ghcr.io/tikkr-dev/chatgpt:unraid-candidate-<full-commit-sha>` after the image
build and offline resource tests pass, but before the hosted Firefox check.
This is explicitly an unvalidated browser-runtime candidate, not a stable
release. Pull the exact commit tag onto Now and test it separately with the
normal non-root user, without production appdata or account credentials.
Use `deploy/unraid/smoke-firefox.py` from the same commit. The existing stable
`unraid` tag is still gated on all CI checks on main. No automatic deployment
or replacement of the existing Unraid template is performed.
