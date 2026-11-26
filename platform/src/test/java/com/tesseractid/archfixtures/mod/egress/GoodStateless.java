package com.tesseractid.archfixtures.mod.egress;

import java.net.URI;
import java.net.http.HttpClient;
import java.time.Duration;
import java.util.List;
import org.slf4j.Logger;
import org.slf4j.LoggerFactory;
import org.springframework.boot.context.properties.ConfigurationProperties;
import org.springframework.web.client.RestClient;

/** Allowed field kinds only. */
public final class GoodStateless {
  static final String NAME = "egress";
  static final Logger LOG = LoggerFactory.getLogger(GoodStateless.class);
  private final int limit = 1;
  private final Mode mode = Mode.ONE;
  private final URI address = null;
  private final Duration timeout = null;
  private final HttpClient client = null;
  private final RestClient rest = null;
  private final Settings settings = null;
  private final GoodTransport other = null;

  enum Mode {
    ONE
  }

  @ConfigurationProperties("fixture.egress")
  record Settings(List<String> allowedHosts) {}
}
