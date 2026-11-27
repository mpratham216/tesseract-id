package com.tesseractid.archfixtures.mod.connectors;

public class BadSocketFactory {
  Object use() throws Exception {
    return javax.net.ssl.SSLSocketFactory.getDefault();
  }
}
