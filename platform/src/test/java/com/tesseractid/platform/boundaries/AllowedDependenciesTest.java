package com.tesseractid.platform.boundaries;

import static org.assertj.core.api.Assertions.assertThat;
import static org.assertj.core.api.Assertions.assertThatThrownBy;

import com.tesseractid.platform.TesseractPlatformApplication;
import java.util.Arrays;
import java.util.List;
import org.junit.jupiter.api.Test;
import org.springframework.modulith.ApplicationModule;
import org.springframework.modulith.core.ApplicationModules;

/**
 * C2 plan "Module boundaries" rule 1: explicit allowedDependencies on every module. {@code
 * ModularityTests} runs verify() on the application.
 */
class AllowedDependenciesTest {

  /** The module's declared list, or null when it declares none. */
  private static String[] declared(String basePackage) {
    ApplicationModule annotation;
    try {
      annotation =
          Class.forName(basePackage + ".package-info").getAnnotation(ApplicationModule.class);
    } catch (ClassNotFoundException e) {
      return null;
    }
    if (annotation == null) {
      return null;
    }
    try {
      Object unset = ApplicationModule.class.getMethod("allowedDependencies").getDefaultValue();
      String[] declared = annotation.allowedDependencies();
      return Arrays.equals(declared, (String[]) unset) ? null : declared;
    } catch (NoSuchMethodException e) {
      throw new AssertionError(e);
    }
  }

  @Test
  void everyModuleDeclaresItsAllowedDependencies() {
    List<String> modules =
        ApplicationModules.of(TesseractPlatformApplication.class).stream()
            .map(module -> module.getBasePackage().getName())
            .toList();

    assertThat(modules).contains("com.tesseractid.platform.egress");
    assertThat(modules).allSatisfy(module -> assertThat(declared(module)).as(module).isNotNull());
  }

  @Test
  void egressMayDependOnNoModule() {
    assertThat(declared("com.tesseractid.platform.egress")).isNotNull().isEmpty();
  }

  @Test
  void verificationMayDependOnIrOnly() { // VS-A1 test 11, ADR-0010 point 2
    assertThat(declared("com.tesseractid.platform.verification")).containsExactly("ir");
  }

  @Test
  void aModuleWithoutAnExplicitListIsDetected() {
    assertThat(declared("com.tesseractid.modulefixtures.beta")).isNull();
    assertThat(declared("com.tesseractid.modulefixtures.alpha")).isNotNull().isEmpty();
  }

  @Test
  void verifyFailsForADependencyThatIsNotAllowed() {
    ApplicationModules fixtures =
        ApplicationModules.of("com.tesseractid.modulefixtures", location -> true);

    assertThatThrownBy(fixtures::verify).hasMessageContaining("alpha").hasMessageContaining("beta");
  }
}
