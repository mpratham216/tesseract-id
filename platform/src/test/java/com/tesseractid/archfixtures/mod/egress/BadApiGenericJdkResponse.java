package com.tesseractid.archfixtures.mod.egress;

import java.net.http.HttpResponse;
import java.util.Optional;

public class BadApiGenericJdkResponse {
  public Optional<HttpResponse<byte[]>> last() {
    return Optional.empty();
  }
}
