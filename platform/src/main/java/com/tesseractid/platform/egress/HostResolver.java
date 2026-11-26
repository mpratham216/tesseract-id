package com.tesseractid.platform.egress;

import java.net.InetAddress;
import java.net.UnknownHostException;
import java.util.List;

/** Feeds the address check. A bean so that tests can replace it; never set by a property. */
public interface HostResolver {

  List<InetAddress> resolve(String host) throws UnknownHostException;
}
