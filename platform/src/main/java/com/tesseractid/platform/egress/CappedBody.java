package com.tesseractid.platform.egress;

import java.io.ByteArrayInputStream;
import java.io.InputStream;
import org.springframework.http.HttpHeaders;
import org.springframework.http.HttpStatusCode;
import org.springframework.http.client.ClientHttpResponse;

/**
 * The only response an authorizer or the RestClient sees: already read, capped and scanned. It
 * holds the status, the two surviving headers and the body, which is empty unless the status is
 * 2xx.
 */
final class CappedBody implements ClientHttpResponse {

  private final HttpStatusCode status;
  private final HttpHeaders headers;
  private final byte[] body;

  CappedBody(HttpStatusCode status, HttpHeaders headers, byte[] body) {
    this.status = status;
    this.headers = HttpHeaders.readOnlyHttpHeaders(headers);
    this.body = body;
  }

  @Override
  public HttpStatusCode getStatusCode() {
    return status;
  }

  @Override
  public String getStatusText() {
    return "";
  }

  @Override
  public HttpHeaders getHeaders() {
    return headers;
  }

  @Override
  public InputStream getBody() {
    return new ByteArrayInputStream(body);
  }

  @Override
  public void close() {
    // nothing is open: the network response was closed once it had been read
  }
}
