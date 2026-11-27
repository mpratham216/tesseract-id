package com.tesseractid.archfixtures.mod.egress;

public class KeepsThreadLocal {
  private static final ThreadLocal<String> LAST = new ThreadLocal<>();
}
