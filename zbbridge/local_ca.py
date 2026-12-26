# Pre-script of the tasmota32-zbbrdgpro environment (platformio_override.ini): writes the INCLUDE_LOCAL_CERT
# headers, Tasmota's compiled-in extra trust anchor, from the mosquitto app's CA certificate. BearSSL needs two things
# from the certificate: the CA's name (its subject, DER-encoded, matched against the broker certificate's issuer) and
# its public key (the P-256 point Q). Only the standard library: this runs in PlatformIO's own Python.
import os
import ssl
from collections import namedtuple

Import("env")

CA_PEM = "zbbridge/mosquitto-app-ca.pem"
OUT_DIR = "tasmota/include"
# DER of AlgorithmIdentifier { id-ecPublicKey, prime256v1 }
P256_ALGORITHM = bytes.fromhex("301306072a8648ce3d020106082a8648ce3d030107")

DESCRIPTOR = """\
	{
		{ (unsigned char *)Local_CA_DN, sizeof Local_CA_DN },
		BR_X509_TA_CA,
		{
			BR_KEYTYPE_EC,
			{ .ec = {
				BR_EC_secp256r1,
				(unsigned char *)Local_CA_EC_Q, sizeof Local_CA_EC_Q,
			} }
		}
	}
"""

# raw: the whole element, header included; content: its value
Element = namedtuple("Element", "tag raw content")


def elements(der):
    """The DER elements that follow each other in der, each a tag byte, a length and the content."""
    found, i = [], 0
    while i < len(der):
        tag, length, header = der[i], der[i + 1], 2
        if length & 0x80:  # long form: the low bits count the length bytes that follow
            count = length & 0x7F
            length = int.from_bytes(der[i + 2:i + 2 + count], "big")
            header += count
        end = i + header + length
        found.append(Element(tag, der[i:end], der[i + header:end]))
        i = end
    return found


def name_and_key(cert_der):
    """The certificate's subject (DER) and its P-256 public key Q."""
    (certificate,) = elements(cert_der)
    tbs = elements(certificate.content)[0]  # then the signature algorithm and the signature
    fields = elements(tbs.content)
    if fields[0].tag == 0xA0:  # the optional [0] version
        fields = fields[1:]
    serial, signature, issuer, validity, subject, public_key_info = fields[:6]
    algorithm, bit_string = elements(public_key_info.content)
    if algorithm.raw != P256_ALGORITHM:
        raise ValueError(f"{CA_PEM}: the key isn't EC P-256")
    q = bit_string.content[1:]  # a BIT STRING's first byte counts its unused bits (none here)
    return subject.raw, q


def c_array(name, data, progmem=False):
    rows = [", ".join(f"0x{b:02X}" for b in data[i:i + 12]) for i in range(0, len(data), 12)]
    keyword = "PROGMEM " if progmem else ""
    return f"static const unsigned char {keyword}{name}[] = {{\n\t" + ",\n\t".join(rows) + "\n};\n"


def write_if_changed(path, text):
    # an unchanged header keeps its timestamp, so the files including it aren't recompiled
    if os.path.exists(path) and open(path).read() == text:
        return
    with open(path, "w") as f:
        f.write(text)
    print(f"local_ca.py: wrote {path}")


project = env.subst("$PROJECT_DIR")
with open(os.path.join(project, CA_PEM)) as f:
    dn, q = name_and_key(ssl.PEM_cert_to_DER_cert(f.read()))
head = f"// Generated from {CA_PEM} by zbbridge/local_ca.py at every build.\n"
write_if_changed(os.path.join(project, OUT_DIR, "local_ca_data.h"),
                 head + c_array("Local_CA_DN", dn, progmem=True) + "\n" + c_array("Local_CA_EC_Q", q))
write_if_changed(os.path.join(project, OUT_DIR, "local_ca_descriptor.h"), head + DESCRIPTOR)
