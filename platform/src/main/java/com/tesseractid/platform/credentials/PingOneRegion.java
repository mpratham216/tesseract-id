package com.tesseractid.platform.credentials;

/** PingOne's regions and the domain suffix of each one's hosts. */
enum PingOneRegion {
  NA("com"),
  CA("ca"),
  EU("eu"),
  AU("com.au"),
  SG("sg"),
  ASIA("asia");

  final String suffix;

  PingOneRegion(String suffix) {
    this.suffix = suffix;
  }
}
