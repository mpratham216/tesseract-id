package com.tesseractid.platform.verification;

import java.util.List;
import java.util.concurrent.CopyOnWriteArrayList;

/** Test double for the EngineClient port: records what it was given, answers with {@code reply}. */
class StubEngineClient implements EngineClient {

  final List<byte[]> received = new CopyOnWriteArrayList<>();
  volatile byte[] reply = new byte[0];

  void reset() {
    received.clear();
    reply = new byte[0];
  }

  @Override
  public byte[] verify(byte[] snapshot) {
    received.add(snapshot.clone());
    return reply;
  }
}
