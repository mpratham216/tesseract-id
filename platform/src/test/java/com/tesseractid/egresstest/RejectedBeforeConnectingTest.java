package com.tesseractid.egresstest;

import static org.assertj.core.api.Assertions.assertThat;

import com.tesseractid.platform.egress.EgressClients;
import com.tesseractid.platform.egress.EgressException;
import com.tesseractid.platform.egress.HostResolver;
import java.net.InetAddress;
import java.net.URI;
import java.net.UnknownHostException;
import java.util.List;
import java.util.Locale;
import java.util.Map;
import java.util.concurrent.atomic.AtomicReference;
import java.util.stream.Stream;
import org.junit.jupiter.api.Test;
import org.junit.jupiter.params.ParameterizedTest;
import org.junit.jupiter.params.provider.Arguments;
import org.junit.jupiter.params.provider.CsvSource;
import org.junit.jupiter.params.provider.MethodSource;
import org.junit.jupiter.params.provider.ValueSource;

/**
 * S2 criterion 2. A tripwire socket on localhost counts TCP connections. Where the URI rules are
 * under test the resolver calls every host public, so only a URI rule can reject.
 */
class RejectedBeforeConnectingTest extends EgressTestSupport {

  /** {P} is the allow-listed tripwire port, {Q} a second tripwire that is not allow-listed. */
  static Stream<Arguments> badTargets() {
    return Stream.of(
        // not https
        target("http://localhost:{P}", "http://localhost:{P}/x"),
        target("https://localhost:{P}", "http://localhost:{P}/x"),
        // other host or port; not allow-listed even when it is the bound origin
        target("https://localhost:{P}", "https://127.0.0.1:{P}/x"),
        target("https://localhost:{P}", "https://localhost:{Q}/x"),
        target("https://localhost:{Q}", "https://localhost:{Q}/x"),
        target("https://127.0.0.1:{P}", "https://127.0.0.1:{P}/x"),
        // userinfo, including a look-alike authority
        target("https://localhost:{P}", "https://user@localhost:{P}/x"),
        target("https://localhost:{P}", "https://user:synthetic@localhost:{P}/x"),
        target("https://localhost:{P}", "https://@localhost:{P}/x"),
        target("https://user@localhost:{P}", "https://user@localhost:{P}/x"),
        target("https://localhost:{P}", "https://localhost:{P}@localhost:{Q}/x"),
        // sub-domain and suffix look-alikes (.invalid never resolves for real)
        same("https://evil.api.vendor.invalid"),
        same("https://api.vendor.invalid.evil.invalid"),
        same("https://evilapi.vendor.invalid"),
        same("https://vendor.invalid"),
        target("https://api.vendor.invalid", "https://evil.api.vendor.invalid/x"),
        same("https://sub.localhost:{P}"),
        // trailing dot and encoded hosts
        same("https://localhost.:{P}"),
        target("https://localhost:{P}", "https://localhost.:{P}/x"),
        same("https://%6Cocalhost:{P}"),
        target("https://localhost:{P}", "https://%6C%6F%63%61%6C%68%6F%73%74:{P}/x"),
        same("https://localhost%2E:{P}"),
        same("https://2130706433:{P}"),
        same("https://0x7f000001:{P}"),
        same("https://127.1:{P}"),
        // a full-width "l"
        same("https://ｌocalhost:{P}"),
        // not an absolute https URI
        target("https://localhost:{P}", "/relative"),
        target("https://localhost:{P}", "//localhost:{Q}/x"),
        target("https://localhost:{P}", "https:opaque"));
  }

  private static Arguments target(String origin, String uri) {
    return Arguments.of(origin, uri);
  }

  private static Arguments same(String origin) {
    return Arguments.of(origin, origin + "/x");
  }

  @ParameterizedTest(name = "origin {0} request {1}")
  @MethodSource("badTargets")
  void aBadTargetIsRejectedWithoutAConnection(String origin, String uri) throws Exception {
    var wire = tripwire();
    var other = tripwire();
    EgressClients clients =
        egress(resolvingTo(PUBLIC), allow("localhost:" + wire.port(), "api.vendor.invalid:443"));
    Map<String, String> ports =
        Map.of("{P}", String.valueOf(wire.port()), "{Q}", String.valueOf(other.port()));
    for (var port : ports.entrySet()) {
      origin = origin.replace(port.getKey(), port.getValue());
      uri = uri.replace(port.getKey(), port.getValue());
    }
    URI boundOrigin = URI.create(origin);
    URI requested = URI.create(uri);

    assertRejected(() -> clients.vendor(boundOrigin, bearer()).get(requested));

    assertThat(wire.settledConnections()).isZero();
    assertThat(other.settledConnections()).isZero();
  }

  /**
   * TES-63. The resolver is asked only after the allow-list check, so its failure (IO_ERROR) shows
   * the host passed, without any network. The Turkish locale catches a lower-casing without
   * Locale.ROOT, which would turn "I" into a dotless i.
   */
  @ParameterizedTest(name = "allowed {0} request {1}")
  @CsvSource({
    "api.vendor.example:443, https://API.Vendor.example/x",
    "API.Vendor.EXAMPLE:443, https://api.vendor.example/x",
    "Api.Vendor.example:443, https://aPI.vENDOR.EXAMPLE:443/x",
    "api.vendor.example:443, https://API.VENDOR.EXAMPLE/x"
  })
  void theAllowListMatchesTheHostIgnoringCase(String allowed, String uri) {
    Locale previous = Locale.getDefault();
    Locale.setDefault(Locale.forLanguageTag("tr-TR"));
    try {
      URI target = URI.create(uri);
      EgressClients clients = egress(unresolved(), allow(allowed));

      assertThat(assertEgressFailure(() -> clients.vendor(target, bearer()).get(target)).category())
          .isEqualTo(EgressException.Category.IO_ERROR);
      assertThat(
              assertEgressFailure(
                      () -> clients.tokenEndpoint(target).post(Map.of("grant_type", "x")))
                  .category())
          .isEqualTo(EgressException.Category.IO_ERROR);
    } finally {
      Locale.setDefault(previous);
    }
  }

  @ParameterizedTest
  @ValueSource(
      strings = {
        "https://EVIL.API.Vendor.example/x",
        "https://API.Vendor.EXAMPLE.Evil.example/x",
        "https://API2.Vendor.example/x",
        "https://API.Vendor.example:8443/x"
      })
  void aDifferentHostOrPortInAnyCaseIsStillRefused(String uri) {
    URI target = URI.create(uri);
    EgressClients clients = egress(unresolved(), allow("Api.Vendor.example:443"));

    assertRejected(() -> clients.vendor(target, bearer()).get(target));
    assertRejected(() -> clients.tokenEndpoint(target).post(Map.of("grant_type", "x")));
  }

  private static HostResolver unresolved() {
    return host -> {
      throw new UnknownHostException("synthetic");
    };
  }

  @Test
  void anotherAllowListedOriginIsStillNotTheBoundOne() throws Exception {
    var bound = httpsStub();
    var alsoAllowed = httpsStub();
    EgressClients clients =
        egress(
            resolvingTo(PUBLIC),
            allow("localhost:" + bound.port(), "localhost:" + alsoAllowed.port()));
    var client = clients.vendor(https(bound.port(), ""), bearer());
    assertThat(client.get(https(bound.port(), "/page1")).status()).isEqualTo(200);

    // a foreign next link on a later request of the same client
    assertRejected(() -> client.get(https(alsoAllowed.port(), "/page2")));

    assertThat(alsoAllowed.received).isEmpty();
  }

  @ParameterizedTest
  @ValueSource(booleans = {true, false})
  void anEmptyAllowListAllowsNothing(boolean unset) throws Exception {
    var wire = tripwire();
    String[] properties = unset ? new String[0] : new String[] {allow()};
    EgressClients clients = egress(resolvingTo(PUBLIC), properties);
    URI uri = https(wire.port(), "/x");

    assertRejected(() -> clients.vendor(https(wire.port(), ""), bearer()).get(uri));
    assertRejected(() -> clients.tokenEndpoint(uri).post(Map.of("grant_type", "x")));

    assertThat(wire.settledConnections()).isZero();
  }

  /** The resolver answers with the blocked address; a missed check would reach the tripwire. */
  @ParameterizedTest
  @ValueSource(
      strings = {
        // IPv4: loopback, any-local, link-local, private, CGNAT, multicast
        "127.0.0.1",
        "127.255.255.254",
        "0.0.0.0",
        "169.254.169.254",
        "169.254.0.1",
        "10.0.0.1",
        "10.255.255.254",
        "172.16.0.1",
        "172.31.255.254",
        "192.168.0.1",
        "192.168.255.254",
        "100.64.0.1",
        "100.127.255.254",
        "224.0.0.1",
        "239.255.255.250",
        // IPv6: loopback, any-local, link-local, site-local, ULA, multicast
        "::1",
        "::",
        "fe80::1",
        "febf::1",
        "fec0::1",
        "fc00::1",
        "fd00:ec2::254",
        "fdff:ffff::1",
        "ff02::1",
        "ff0e::1",
        // IPv4-mapped forms
        "::ffff:127.0.0.1",
        "::ffff:10.0.0.1",
        "::ffff:169.254.169.254"
      })
  void aBlockedAddressIsRejectedWithoutAConnection(String address) throws Exception {
    var wire = tripwire();
    EgressClients clients = egress(resolvingTo(address), allow("localhost:" + wire.port()));
    URI uri = https(wire.port(), "/x");

    assertRejected(() -> clients.vendor(https(wire.port(), ""), bearer()).get(uri));
    assertRejected(() -> clients.tokenEndpoint(uri).post(Map.of("grant_type", "x")));

    assertThat(wire.settledConnections()).isZero();
  }

  /** The neighbours of the blocked ranges are public: the ranges must not be too wide. */
  @ParameterizedTest
  @ValueSource(
      strings = {
        "100.63.255.254",
        "100.128.0.1",
        "172.15.255.254",
        "172.32.0.1",
        "169.253.255.254",
        "192.169.0.1",
        "11.0.0.1",
        "2606:4700::1111"
      })
  void aPublicAddressIsAllowed(String address) throws Exception {
    var stub = httpsStub();
    EgressClients clients = egress(resolvingTo(address), allow("localhost:" + stub.port()));

    var response = clients.vendor(https(stub.port(), ""), bearer()).get(https(stub.port(), "/x"));

    assertThat(response.status()).isEqualTo(200);
  }

  @ParameterizedTest
  @ValueSource(
      strings = {
        PUBLIC + " 10.0.0.1",
        "10.0.0.1 " + PUBLIC,
        PUBLIC + " 127.0.0.1",
        PUBLIC + " ::1",
        PUBLIC + " 2606:4700::1111 fd00::1"
      })
  void oneNonPublicAddressAmongPublicOnesRejectsTheHost(String addresses) throws Exception {
    var wire = tripwire();
    EgressClients clients =
        egress(resolvingTo(addresses.split(" ")), allow("localhost:" + wire.port()));

    assertRejected(
        () -> clients.vendor(https(wire.port(), ""), bearer()).get(https(wire.port(), "/x")));

    assertThat(wire.settledConnections()).isZero();
  }

  @Test
  void aHostWithNoAddressIsNotContacted() throws Exception {
    var wire = tripwire();
    EgressClients clients = egress(resolvingTo(), allow("localhost:" + wire.port()));

    assertEgressFailure(
        () -> clients.vendor(https(wire.port(), ""), bearer()).get(https(wire.port(), "/x")));

    assertThat(wire.settledConnections()).isZero();
  }

  @Test
  void theAddressIsCheckedOnEveryRequestNotOnlyTheFirst() throws Exception {
    var stub = httpsStub();
    AtomicReference<String> answer = new AtomicReference<>(PUBLIC);
    HostResolver changing = host -> List.of(InetAddress.getByName(answer.get()));
    EgressClients clients = egress(changing, allow("localhost:" + stub.port()));
    var client = clients.vendor(https(stub.port(), ""), bearer());
    assertThat(client.get(https(stub.port(), "/page1")).status()).isEqualTo(200);

    answer.set("169.254.169.254");

    assertRejected(() -> client.get(https(stub.port(), "/page2")));
    assertThat(stub.received).hasSize(1);
  }

  /** No test resolver: the production resolver and rules must block loopback. */
  @ParameterizedTest
  @ValueSource(strings = {"localhost", "127.0.0.1", "[::1]"})
  void withoutTheTestBeanLoopbackIsBlocked(String host) throws Exception {
    var wire = track(new Stubs.Tripwire(InetAddress.getByName(host)));
    String hostPort = host + ":" + wire.port();
    EgressClients clients = egress(null, allow(hostPort));
    URI origin = URI.create("https://" + hostPort);

    assertRejected(() -> clients.vendor(origin, bearer()).get(origin.resolve("/x")));

    assertThat(wire.settledConnections()).isZero();
  }

  /** The exception for tests is a bean only: no property may open the address rules. */
  @Test
  void noObviousPropertyOpensPrivateAddresses() throws Exception {
    var wire = tripwire();
    EgressClients clients =
        egress(
            null,
            allow("localhost:" + wire.port()),
            "tesseract.egress.allow-private-addresses=true",
            "tesseract.egress.allow-loopback=true",
            "tesseract.egress.allow-insecure=true");

    assertRejected(
        () -> clients.vendor(https(wire.port(), ""), bearer()).get(https(wire.port(), "/x")));

    assertThat(wire.settledConnections()).isZero();
  }

  @ParameterizedTest
  @ValueSource(
      strings = {
        "http://localhost:{P}/token",
        "https://127.0.0.1:{P}/token",
        "https://user:synthetic@localhost:{P}/token",
        "https://localhost.:{P}/token",
        "https://evil.api.vendor.invalid/token"
      })
  void theTokenEndpointFollowsTheSameTargetRules(String template) throws Exception {
    var wire = tripwire();
    EgressClients clients =
        egress(resolvingTo(PUBLIC), allow("localhost:" + wire.port(), "api.vendor.invalid:443"));
    URI uri = URI.create(template.replace("{P}", String.valueOf(wire.port())));

    assertRejected(
        () -> clients.tokenEndpoint(uri).post(Map.of("client_secret", "synthetic-secret-9")),
        "synthetic-secret-9");

    assertThat(wire.settledConnections()).isZero();
  }
}
