package com.tesseractid.archfixtures.mod.connectors;

public class BadSocketChannel {
  Object use() throws Exception {
    return java.nio.channels.SocketChannel.open();
  }
}
