package com.tesseractid.platform.egress;

import java.net.Inet4Address;
import java.net.InetAddress;

/** SSRF check: which resolved addresses a vendor or token host may have. */
final class PublicAddresses {

  private PublicAddresses() {}

  static boolean isPublic(InetAddress address) {
    byte[] bytes = address.getAddress();
    int first = bytes[0] & 0xff;
    int second = bytes[1] & 0xff;
    if (!(address instanceof Inet4Address)) {
      // Only global unicast (2000::/3), which excludes loopback, link-local, ULA, multicast and
      // NAT64. 6to4 (2002::/16) is out too: it embeds an IPv4 address that could be private.
      return (first & 0xe0) == 0x20 && !(first == 0x20 && second == 0x02);
    }
    int third = bytes[2] & 0xff;
    return !(first == 0 // "this network", any-local included
        || first == 10
        || first == 127
        || first >= 224 // multicast, reserved, broadcast
        || (first == 100 && (second & 0xc0) == 64) // CGNAT
        || (first == 169 && second == 254) // link-local, cloud metadata
        || (first == 172 && (second & 0xf0) == 16)
        || (first == 192 && second == 168)
        || (first == 192 && second == 0 && third == 0) // IETF protocol assignments
        || (first == 198 && (second & 0xfe) == 18)); // benchmarking
  }
}
