package com.tesseractid.archfixtures.mod.wormhole;

import com.tesseractid.archfixtures.mod.credentials.VendorAuthorizer;
import com.tesseractid.archfixtures.mod.egress.EgressClients;

/** Allowed: wormhole uses credentials and EgressClients.vendor. */
public class GoodWormhole {
  Object read(EgressClients clients, VendorAuthorizer authorizer) {
    authorizer.origin();
    return clients.vendor();
  }
}
