package com.tesseractid.archfixtures.mod.wormhole;

import com.tesseractid.archfixtures.mod.egress.EgressClients;
import java.util.function.Supplier;

public class BadWormholeReferencesTokenEndpoint {
  Supplier<Object> read(EgressClients clients) {
    return clients::tokenEndpoint;
  }
}
