package com.tesseractid.platform.egress;

import static com.tesseractid.platform.egress.EgressException.Category.BINDING_REJECTED;
import static com.tesseractid.platform.egress.EgressException.Category.BODY_TOO_LARGE;
import static com.tesseractid.platform.egress.EgressException.Category.CREDENTIAL_ECHO;
import static com.tesseractid.platform.egress.EgressException.Category.TIMEOUT;
import static com.tesseractid.platform.egress.EgressException.Category.UNSUPPORTED_ENCODING;

import java.io.IOException;
import java.io.InputStream;
import java.io.OutputStream;
import java.net.URI;
import java.util.List;
import java.util.Map;
import java.util.function.BooleanSupplier;
import org.springframework.http.HttpHeaders;
import org.springframework.http.HttpMethod;
import org.springframework.http.client.ClientHttpRequest;
import org.springframework.http.client.ClientHttpResponse;

/**
 * One request, wrapped below every interceptor: {@link #execute} sees the headers that are really
 * sent, and nothing above it sees the response before it has been scanned.
 */
final class Exchange implements ClientHttpRequest {

  /** What the request authenticates with, and so which header the echo guard reads. */
  enum Sends {
    BEARER_TOKEN,
    VAULT_HEADER,
    /** The token endpoint sends a client secret, not a token: the guard does not apply. */
    CLIENT_SECRET
  }

  static final String REQUEST_ID = "request-id";

  private static final int MAX_BODY_BYTES = 32 * 1024 * 1024;
  private static final String TOKEN68 = "[A-Za-z0-9._~+/-]+=*";
  private static final List<String> SURVIVING_HEADERS =
      List.of(HttpHeaders.RETRY_AFTER, REQUEST_ID);

  private final ClientHttpRequest delegate;
  private final Sends sends;
  private final BooleanSupplier expired;

  Exchange(ClientHttpRequest delegate, Sends sends, BooleanSupplier expired) {
    this.delegate = delegate;
    this.sends = sends;
    this.expired = expired;
  }

  @Override
  public ClientHttpResponse execute() throws IOException {
    // a local: nothing keeps the token after this exchange
    String token =
        switch (sends) {
          case BEARER_TOKEN -> onlyToken(HttpHeaders.AUTHORIZATION, "Bearer ");
          case VAULT_HEADER -> onlyToken("X-Vault-Token", "");
          case CLIENT_SECRET -> null;
        };
    try (ClientHttpResponse response = delegate.execute();
        InputStream in = response.getBody()) {
      return scanned(response, in, token);
    }
  }

  /** Nothing is sent without exactly one such header holding a token68. */
  private String onlyToken(String header, String scheme) {
    List<String> values = delegate.getHeaders().getOrEmpty(header);
    if (values.size() != 1 || !values.getFirst().matches(scheme + TOKEN68)) {
      throw new EgressException(BINDING_REJECTED);
    }
    return values.getFirst().substring(scheme.length());
  }

  /** Any refusal throws its category alone: no status, header or body comes with it. */
  private CappedBody scanned(ClientHttpResponse response, InputStream in, String token)
      throws IOException {
    HttpHeaders headers = response.getHeaders();
    if (!headers.getOrEmpty(HttpHeaders.CONTENT_ENCODING).stream()
        .allMatch("identity"::equalsIgnoreCase)) {
      in.close(); // do not download what is refused
      throw new EgressException(UNSUPPORTED_ENCODING);
    }
    byte[] body = in.readNBytes(MAX_BODY_BYTES + 1);
    if (body.length > MAX_BODY_BYTES) {
      in.close();
      throw new EgressException(BODY_TOO_LARGE);
    }
    if (expired.getAsBoolean()) {
      // the deadline closes the stream, which can look like the normal end of a cut body
      throw new EgressException(TIMEOUT);
    }
    HttpHeaders surviving = new HttpHeaders();
    SURVIVING_HEADERS.forEach(name -> surviving.addAll(name, headers.getOrEmpty(name)));
    boolean success = response.getStatusCode().is2xxSuccessful();
    if (token != null) {
      boolean inHeader =
          SURVIVING_HEADERS.stream()
              .flatMap(name -> surviving.getOrEmpty(name).stream())
              .anyMatch(value -> EchoGuard.echoes(value, token));
      if (inHeader || EchoGuard.echoes(body, token)) {
        throw new EgressException(CREDENTIAL_ECHO);
      }
      if (success && !EchoGuard.isStrictUtf8(body)) {
        throw new EgressException(UNSUPPORTED_ENCODING);
      }
    }
    return new CappedBody(response.getStatusCode(), surviving, success ? body : new byte[0]);
  }

  @Override
  public HttpMethod getMethod() {
    return delegate.getMethod();
  }

  @Override
  public URI getURI() {
    return delegate.getURI();
  }

  @Override
  public HttpHeaders getHeaders() {
    return delegate.getHeaders();
  }

  @Override
  public Map<String, Object> getAttributes() {
    return delegate.getAttributes();
  }

  @Override
  public OutputStream getBody() throws IOException {
    return delegate.getBody();
  }
}
