package com.tesseractid.archfixtures.mod.connectors;

public class BadOpenStream {
  Object use() throws Exception {
    return java.net.URI.create("file:/x").toURL().openStream();
  }
}
