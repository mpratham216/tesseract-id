package com.tesseractid.platform.system;

import java.util.List;
import java.util.Set;
import java.util.regex.Pattern;
import org.springframework.boot.context.properties.ConfigurationProperties;
import org.springframework.boot.context.properties.EnableConfigurationProperties;
import org.springframework.boot.web.servlet.FilterRegistrationBean;
import org.springframework.context.annotation.Bean;
import org.springframework.context.annotation.Configuration;
import org.springframework.core.Ordered;

/** Registers {@link HostAllowList} on every path, ahead of everything that reads a request. */
@Configuration(proxyBeanMethods = false)
@EnableConfigurationProperties(HostAllowListConfig.Inbound.class)
class HostAllowListConfig {

  /** Host names only: no port, no wildcard, no IPv6 literal. A bad list stops startup. */
  @ConfigurationProperties("tesseract.inbound")
  record Inbound(List<String> allowedHostNames) {

    private static final Pattern NAME = Pattern.compile("[a-z0-9.-]{1,253}");

    Inbound {
      if (allowedHostNames == null
          || allowedHostNames.isEmpty()
          || !allowedHostNames.stream().allMatch(name -> NAME.matcher(name).matches())) {
        throw new IllegalArgumentException(
            "tesseract.inbound.allowed-host-names needs lower-case DNS names or IPv4 addresses");
      }
    }
  }

  @Bean
  FilterRegistrationBean<HostAllowList> hostAllowList(Inbound inbound) {
    var registration =
        new FilterRegistrationBean<>(new HostAllowList(Set.copyOf(inbound.allowedHostNames())));
    registration.addUrlPatterns("/*");
    registration.setOrder(Ordered.HIGHEST_PRECEDENCE);
    return registration;
  }
}
