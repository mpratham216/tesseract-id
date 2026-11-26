package com.tesseractid.archfixtures.mod.connectors;

public class BadJdkHttpClient {
  Object use() throws Exception {
    return java.net.http.HttpClient.newHttpClient();
  }
}
