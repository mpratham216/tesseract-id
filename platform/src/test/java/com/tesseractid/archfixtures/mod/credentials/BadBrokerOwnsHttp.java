package com.tesseractid.archfixtures.mod.credentials;

import org.springframework.web.client.RestClient;

public class BadBrokerOwnsHttp {
  Object client() {
    return RestClient.create();
  }
}
