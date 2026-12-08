package com.tesseractid.platform.credentials;

import java.net.URI;
import org.springframework.stereotype.Component;

/**
 * Where a PingOne secret may go. A bean so that tests can point it at a fake; never a property or
 * input, because the destination of a secret has the secret's trust level.
 */
interface PingOneHosts {

  URI api(PingOneRegion region);

  URI auth(PingOneRegion region);

  @Component
  class Fixed implements PingOneHosts {

    @Override
    public URI api(PingOneRegion region) {
      return URI.create("https://api.pingone." + region.suffix);
    }

    @Override
    public URI auth(PingOneRegion region) {
      return URI.create("https://auth.pingone." + region.suffix);
    }
  }
}
