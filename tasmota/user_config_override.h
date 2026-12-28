#ifndef _USER_CONFIG_OVERRIDE_H_
#define _USER_CONFIG_OVERRIDE_H_

// MQTT over TLS with a client certificate and private key, stored with the TlsKey command
#define USE_MQTT_CLIENT_CERT

// the mosquitto app's certificate authority as an extra trust anchor (include/local_ca_*.h, written by
// zbbridge/local_ca.py at every build): with SetOption132 0 the broker is checked against it; pinning its key instead
// (SetOption132 1) limits Tasmota to RSA, and its key is EC
#define INCLUDE_LOCAL_CERT

// this fork's latest release, never the official builds: those lack the client certificate support. On the public
// download host (main's follow-upstream workflow puts every release there too, under tasmota/ in the Garage bucket
// `public`); this fork's Extension Manager looks for packages next to it: https://dl.vandra.hu/tasmota/extensions/
#undef  OTA_URL
#define OTA_URL "https://dl.vandra.hu/tasmota/tasmota32-zbbrdgpro.bin"

// appended to the version everywhere it's shown (web UI, Status 2, MQTT): 16.1.0-custom(zbbrdgpro)
#define TASMOTA_VERSION_SUFFIX "-custom"

// the reportable change Tasmota configures on a Zigbee device when it's paired (Z_autoAttributeReporting): the
// temperatures (thermometers, and a thermostat's own temperature and setpoint) on 0.2 °C instead of 0.5
#undef  USE_ZIGBEE_AUTOBIND_TEMPERATURE
#define USE_ZIGBEE_AUTOBIND_TEMPERATURE   0.2     // °C

#endif  // _USER_CONFIG_OVERRIDE_H_
