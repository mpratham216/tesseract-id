package com.tesseractid.archfixtures.mod.wormhole;

import com.tesseractid.archfixtures.mod.egress.EgressClients;

public class BadWormholeCallsVaultWrite {
  Object write(EgressClients clients) {
    return clients.vaultWrite();
  }
}
