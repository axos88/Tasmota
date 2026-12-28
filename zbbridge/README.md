# The ZBBridge-P's Tasmota build

Upstream Tasmota at its latest release, variant `tasmota32-zbbrdgpro`, plus this branch's own commits:

- `tasmota/user_config_override.h`: MQTT client certificates (`USE_MQTT_CLIENT_CERT`: `TlsKey1` the private key,
  the raw 32-byte P-256 number in base64; `TlsKey2` the certificate, DER in base64), the mosquitto app's authority
  as an extra trust anchor (`INCLUDE_LOCAL_CERT`), this fork's latest release as the OTA URL (its copy on
  `https://dl.vandra.hu/tasmota/`), and `TASMOTA_VERSION_SUFFIX "-custom"`, and a 0.2 °C reportable change for
  temperatures in the reporting Tasmota configures on a Zigbee device when it's paired
  (`USE_ZIGBEE_AUTOBIND_TEMPERATURE`, upstream 0.5).
- `lib/libesp32/berry_tasmota/src/embedded/extension_manager.be`: the Extension Manager's repository is the
  `extensions/` folder next to the OTA image (`https://dl.vandra.hu/tasmota/extensions/`), not at the root of its host
  (upstream's `http://otaserver/extensions/`), so the download bucket keeps everything of Tasmota's under `tasmota/`.
  For an OtaUrl without one there, it falls back to the official repository, as it does on any error.
- `platformio_override.ini`: `pio run` builds `tasmota32-zbbrdgpro`, and `zbbridge/local_ca.py` runs before each
  build: it writes the trust anchor, `tasmota/include/local_ca_data.h` and `local_ca_descriptor.h` (ignored by
  git), from `zbbridge/mosquitto-app-ca.pem` (`mosquitto cert ca` on the Pi prints the authority's certificate).
- `.gitignore`: no longer ignores those two files, upstream's places for local settings.
- `tasmota/tasmota.ino`: appends `TASMOTA_VERSION_SUFFIX` to the version wherever Tasmota shows it (web UI,
  `Status 2`, MQTT): `16.1.0-custom(zbbrdgpro)`.

Upstream changes neither override file, so a rebase can conflict only on `.gitignore` and `tasmota.ino`.

The `main` branch's workflow rebases this branch onto every new upstream release, builds it and publishes it as
this fork's release `<upstream tag>-custom`; see the README there.

## Building by hand

`pio run` → `build_output/firmware/tasmota32-zbbrdgpro.bin` (over the air) and
`tasmota32-zbbrdgpro.factory.bin` (over serial: `esptool --chip esp32 write_flash 0 …`, GPIO0 to GND at power-up).

Flashing a file over the air: `/u4?u4=fct&api=` restarts into safeboot (poll until it answers `true`), then POST
`/u2?fsz=<size>` with the file in the field `u2`; every request with `Referer: http://<ip>/`.

## The device's settings

`SetOption103 1` (TLS), `SetOption132 0` (check the broker against the authorities; `1`, a pinned key, limits
Tasmota to RSA ciphers and the broker's key is EC), `SetOption165 1` (ECDSA), `MqttHost mqtt-tata.vandra.hu`,
`MqttPort 8883`, `MqttUser 0`, `MqttPassword 0` (the login is the certificate's name), `MqttClient somogyi-zbbridge`,
`Topic zbbridge`, `FullTopic somogyi/%topic%/%prefix%/` (the house may use only `somogyi/#`), `OtaUrl 1` (the
build's default above).
