package com.tesseractid.platform.system;

import static org.assertj.core.api.Assertions.assertThat;

import org.junit.jupiter.api.Test;
import org.junit.jupiter.params.ParameterizedTest;
import org.junit.jupiter.params.provider.ValueSource;
import org.springframework.boot.test.context.runner.ApplicationContextRunner;

/** M1-S1 plan section 6, test N2: what the Host allow-list accepts as configuration. */
class HostAllowListConfigTest {

  // By name, so that a missing class fails these tests and not the whole test compilation.
  private static ApplicationContextRunner runner(String allowedHostNames)
      throws ClassNotFoundException {
    return new ApplicationContextRunner()
        .withUserConfiguration(Class.forName("com.tesseractid.platform.system.HostAllowListConfig"))
        .withPropertyValues("tesseract.inbound.allowed-host-names=" + allowedHostNames);
  }

  @Test
  void startsWithTheDefaultList() throws Exception {
    runner("localhost,127.0.0.1").run(context -> assertThat(context).hasNotFailed());
  }

  @ParameterizedTest
  @ValueSource(strings = {"", "*", "localhost:8080", "[::1]", "Localhost"})
  void refusesToStart(String allowedHostNames) throws Exception {
    runner(allowedHostNames).run(context -> assertThat(context).hasFailed());
  }
}
