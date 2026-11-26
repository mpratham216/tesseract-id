package com.tesseractid.egresstest;

import static org.assertj.core.api.Assertions.assertThat;
import static org.assertj.core.api.Assertions.catchThrowable;

import com.tesseractid.platform.egress.EgressClients;
import com.tesseractid.platform.egress.EgressException;
import com.tesseractid.platform.egress.HostResolver;
import java.io.IOException;
import java.io.PrintWriter;
import java.io.StringWriter;
import java.net.InetAddress;
import java.net.URI;
import java.nio.file.Path;
import java.security.KeyStore;
import java.util.ArrayList;
import java.util.List;
import javax.net.ssl.SSLContext;
import org.assertj.core.api.ThrowableAssert.ThrowingCallable;
import org.junit.jupiter.api.AfterAll;
import org.junit.jupiter.api.AfterEach;
import org.junit.jupiter.api.BeforeAll;
import org.junit.jupiter.api.io.TempDir;
import org.springframework.boot.test.context.runner.ApplicationContextRunner;
import org.springframework.boot.test.util.TestPropertyValues;
import org.springframework.context.annotation.AnnotationConfigApplicationContext;
import org.springframework.context.annotation.ComponentScan;
import org.springframework.context.annotation.Configuration;
import org.springframework.http.client.ClientHttpRequestInterceptor;

/**
 * Starts only the egress module (component scan of its package).
 *
 * <p>The one test seam is the {@link HostResolver} bean, which feeds egress's address check. The
 * JDK client still resolves "localhost" itself when it connects, so a resolver that answers with a
 * public address lets egress reach the local stub, and one that answers with a blocked address must
 * stop a request that would otherwise arrive. The stub's TLS certificate is trusted through the JVM
 * default {@link SSLContext}, so egress must use the default and build its client per bean.
 */
abstract class EgressTestSupport {

  /** A syntactically public address, used only as a resolver answer; never connected to. */
  static final String PUBLIC = "93.184.216.34";

  static final String TOKEN = "synthetic-access-token-0001";

  static KeyStore localhostKey;
  static KeyStore otherNameKey;
  private static SSLContext previousDefault;

  private final List<AutoCloseable> closeables = new ArrayList<>();

  @BeforeAll
  static void trustStubCertificates(@TempDir Path dir) throws Exception {
    localhostKey = Stubs.keyPair(dir, "localhost");
    otherNameKey = Stubs.keyPair(dir, "other.invalid");
    previousDefault = SSLContext.getDefault();
    SSLContext.setDefault(Stubs.clientTrusting(localhostKey, otherNameKey));
  }

  @AfterAll
  static void restoreDefaultTrust() {
    SSLContext.setDefault(previousDefault);
  }

  @AfterEach
  void closeResources() throws Exception {
    for (AutoCloseable closeable : closeables.reversed()) {
      closeable.close();
    }
  }

  <T extends AutoCloseable> T track(T resource) {
    closeables.add(resource);
    return resource;
  }

  Stubs.Server httpsStub() throws Exception {
    return track(Stubs.Server.https(Stubs.serverTls(localhostKey)));
  }

  Stubs.Server httpStub() throws IOException {
    return track(Stubs.Server.http());
  }

  Stubs.Tripwire tripwire() throws IOException {
    return track(new Stubs.Tripwire());
  }

  @Configuration(proxyBeanMethods = false)
  @ComponentScan("com.tesseractid.platform.egress")
  static class EgressOnly {}

  static ApplicationContextRunner runner() {
    return new ApplicationContextRunner().withUserConfiguration(EgressOnly.class);
  }

  /** Egress with the given test resolver, or with the production resolver when null. */
  EgressClients egress(HostResolver resolver, String... properties) {
    AnnotationConfigApplicationContext context = new AnnotationConfigApplicationContext();
    TestPropertyValues.of(properties).applyTo(context);
    context.register(EgressOnly.class);
    if (resolver != null) {
      context.registerBean(
          "testHostResolver", HostResolver.class, () -> resolver, bd -> bd.setPrimary(true));
    }
    track(context);
    context.refresh();
    return context.getBean(EgressClients.class);
  }

  static HostResolver resolvingTo(String... addresses) {
    return host -> {
      List<InetAddress> result = new ArrayList<>();
      for (String address : addresses) {
        result.add(InetAddress.getByName(address));
      }
      return result;
    };
  }

  static String allow(String... hostPorts) {
    return "tesseract.egress.allowed-hosts=" + String.join(",", hostPorts);
  }

  static URI https(int port, String pathAndQuery) {
    return URI.create("https://localhost:" + port + pathAndQuery);
  }

  static ClientHttpRequestInterceptor bearer() {
    return (request, body, execution) -> {
      request.getHeaders().setBearerAuth(TOKEN);
      return execution.execute(request, body);
    };
  }

  /** ADR-0008 rule 8: only our exception type, with nothing taken from the HTTP client. */
  static EgressException assertEgressFailure(ThrowingCallable call, String... sentinels) {
    Throwable thrown = catchThrowable(call);
    assertThat(thrown).isExactlyInstanceOf(EgressException.class);
    assertThat(thrown.getCause()).as("no cause").isNull();
    assertThat(thrown.getSuppressed()).as("nothing suppressed").isEmpty();
    StringWriter trace = new StringWriter();
    thrown.printStackTrace(new PrintWriter(trace));
    assertThat(trace.toString()).doesNotContain(TOKEN, "https://", "http://");
    if (sentinels.length > 0) {
      assertThat(trace.toString()).doesNotContain(sentinels);
    }
    return (EgressException) thrown;
  }

  /** Refused by egress's own rules, before anything was sent. */
  static void assertRejected(ThrowingCallable call, String... sentinels) {
    assertThat(assertEgressFailure(call, sentinels).category())
        .isEqualTo(EgressException.Category.BINDING_REJECTED);
  }
}
