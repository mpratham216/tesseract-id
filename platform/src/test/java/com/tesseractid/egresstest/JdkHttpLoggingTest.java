package com.tesseractid.egresstest;

import static org.assertj.core.api.Assertions.assertThat;

import com.tesseractid.platform.egress.EgressClients;
import java.io.PrintWriter;
import java.io.StringWriter;
import org.junit.jupiter.api.Test;
import org.junit.jupiter.params.ParameterizedTest;
import org.junit.jupiter.params.provider.ValueSource;

/** S2 criterion 5: JDK HTTP logging would print Authorization headers, so startup must fail. */
class JdkHttpLoggingTest {

  private static final String PROPERTY = "jdk.httpclient.HttpClient.log";

  @Test
  void egressStartsWhenJdkHttpLoggingIsNotSet() {
    String previous = System.clearProperty(PROPERTY);
    try {
      EgressTestSupport.runner()
          .run(context -> assertThat(context).hasNotFailed().hasSingleBean(EgressClients.class));
    } finally {
      restore(previous);
    }
  }

  @ParameterizedTest
  @ValueSource(strings = {"headers", "requests", "all", "errors,headers"})
  void startupFailsWhenJdkHttpLoggingIsSet(String value) {
    String previous = System.setProperty(PROPERTY, value);
    try {
      EgressTestSupport.runner()
          .run(context -> {
            assertThat(context).hasFailed();
            StringWriter trace = new StringWriter();
            context.getStartupFailure().printStackTrace(new PrintWriter(trace));
            assertThat(trace.toString()).contains(PROPERTY);
          });
    } finally {
      restore(previous);
    }
  }

  private static void restore(String previous) {
    if (previous == null) {
      System.clearProperty(PROPERTY);
    } else {
      System.setProperty(PROPERTY, previous);
    }
  }
}
