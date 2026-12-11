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

The resource tests run without network access. The browser smoke test uses
host networking, init and 256 MiB shared memory to match the Unraid runtime
more closely. It loads only synthetic local content and has no real account
credentials. Neither test certifies upstream login or model availability.
