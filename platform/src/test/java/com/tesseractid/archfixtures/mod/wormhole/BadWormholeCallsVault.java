package com.tesseractid.archfixtures.mod.wormhole;

import com.tesseractid.archfixtures.mod.egress.EgressClients;

public class BadWormholeCallsVault {
  Object read(EgressClients clients) {
    return clients.vault();
  }
}
