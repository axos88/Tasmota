# Tasmota for the Sonoff ZBBridge-P

A fork of [arendst/Tasmota](https://github.com/arendst/Tasmota) for one Sonoff ZBBridge-P: upstream's releases with
MQTT client certificates and a private certificate authority compiled in, and this fork as the OTA source.

- **`zbbridge`**: upstream's latest release plus this build's own commits (see `zbbridge/README.md` there).
- **`main`** (this branch): the workflow that keeps `zbbridge` following upstream.

## The workflow

`.github/workflows/follow-upstream.yml`, every day at 04:37 UTC and by hand (Actions → Follow upstream releases →
Run workflow):

1. When upstream has a newer release than `zbbridge` is based on, it rebases `zbbridge` onto it and pushes it.
   When the rebase doesn't go through cleanly, the run fails and leaves `zbbridge` as it was.
2. When upstream's latest release has no release here yet (`<tag>-custom`), it builds `tasmota32-zbbrdgpro` and
   publishes it as one, with `tasmota32-zbbrdgpro.bin` (over the air) and `.factory.bin` (over serial). Run by
   hand with "release" ticked, it releases the current `zbbridge` as `<tag>-custom.2`, `.3`, ...
3. Every failure is emailed (subject `[axos88/Tasmota] …`, the conflicting files and the run's link in the body),
   through the SMTP server in the secret `SMTP_SERVER` (port 587, STARTTLS), logged in with the secrets
   `SMTP_USERNAME` (also the sender) and `SMTP_PASSWORD`, to the secret `MAIL_TO`.

Run by hand with another branch, it only rebases that one (for trying it out).

It pushes with the deploy key in the `DEPLOY_KEY` secret: the workflow's own token may not push commits that
change `.github/workflows`, and upstream's releases do.

## The device

The build's OTA URL is `https://github.com/axos88/Tasmota/releases/latest/download/tasmota32-zbbrdgpro.bin`
(`OtaUrl 1` sets it), so Firmware Upgrade → Start upgrade, or `Upgrade 1`, takes the latest release.
