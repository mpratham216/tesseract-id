package com.tesseractid.platform.system;

import jakarta.servlet.FilterChain;
import jakarta.servlet.ServletException;
import jakarta.servlet.http.HttpFilter;
import jakarta.servlet.http.HttpServletRequest;
import jakarta.servlet.http.HttpServletResponse;
import java.io.IOException;
import java.util.Collections;
import java.util.List;
import java.util.Locale;
import java.util.Set;
import java.util.regex.Pattern;

/**
 * Rejects any request whose Host is not a configured name, to block DNS rebinding (M1-S1 plan
 * section 4a). The port is ignored; X-Forwarded-Host is never read.
 */
final class HostAllowList extends HttpFilter {

  private static final Pattern HOST = Pattern.compile("([^:]*)(?::[0-9]{1,5})?");

  private final Set<String> allowedNames;

  HostAllowList(Set<String> allowedNames) {
    this.allowedNames = allowedNames;
  }

  @Override
  protected void doFilter(
      HttpServletRequest request, HttpServletResponse response, FilterChain next)
      throws IOException, ServletException {
    // The raw header: getServerName() falls back to the connector's own name.
    List<String> hosts = Collections.list(request.getHeaders("Host"));
    if (hosts.size() == 1 && allowed(hosts.getFirst())) {
      next.doFilter(request, response);
    } else {
      // setStatus, not sendError: no error page, empty body. The header value is never logged.
      response.setStatus(421);
    }
  }

  private boolean allowed(String host) {
    var match = HOST.matcher(host);
    return match.matches() && allowedNames.contains(match.group(1).toLowerCase(Locale.ROOT));
  }
}
