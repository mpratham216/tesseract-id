package com.tesseractid.platform.boundaries;

import static org.assertj.core.api.Assertions.assertThat;

import org.junit.jupiter.api.Test;
import org.springframework.modulith.ApplicationModule;

/**
 * M1-S1a plan section 6, test 10. The other boundary rules (who may depend on {@code credentials},
 * client types, the Vault token setting) are {@link ModuleBoundaryRulesTest}'s, unchanged.
 */
class CredentialsModuleTest {

  @Test
  void credentialsMayDependOnEgressOnly() throws Exception {
    ApplicationModule module =
        Class.forName("com.tesseractid.platform.credentials.package-info")
            .getAnnotation(ApplicationModule.class);

    assertThat(module).isNotNull();
    assertThat(module.allowedDependencies()).containsExactly("egress");
  }
}
