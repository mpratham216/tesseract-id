package com.tesseractid.archfixtures.mod.connectors;

public class BadOpenConnection {
  Object use() throws Exception {
    return java.net.URI.create("file:/x").toURL().openConnection();
  }
}
