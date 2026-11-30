package com.tesseractid.platform.ir;

import java.util.regex.Pattern;

public record Federation(String issuer, FactMfaBehavior mfaBehavior) {

  // printable ASCII without space or '@'
  private static final Pattern ISSUER = Pattern.compile("[!-?A-~]++");

  public Federation {
    Checks.matches(issuer, "issuer", 512, ISSUER);
    Checks.required(mfaBehavior, "mfaBehavior");
  }
}
