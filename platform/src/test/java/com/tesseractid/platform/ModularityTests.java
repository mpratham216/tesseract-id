package com.tesseractid.platform;

import org.junit.jupiter.api.Test;
import org.springframework.modulith.core.ApplicationModules;

class ModularityTests {

  @Test
  void applicationModulesAreValid() {
    ApplicationModules.of(TesseractPlatformApplication.class).verify();
  }
}
