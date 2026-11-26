package com.tesseractid.archfixtures.mod.connectors;

public class BadSocket {
  Object use() throws Exception {
    return new java.net.Socket();
  }
}
