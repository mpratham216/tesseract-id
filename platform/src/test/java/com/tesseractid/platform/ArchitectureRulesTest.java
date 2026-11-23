package com.tesseractid.platform;

import static com.tngtech.archunit.lang.syntax.ArchRuleDefinition.noClasses;
import static com.tngtech.archunit.lang.syntax.ArchRuleDefinition.noFields;

import com.tngtech.archunit.core.importer.ImportOption;
import com.tngtech.archunit.junit.AnalyzeClasses;
import com.tngtech.archunit.junit.ArchTest;
import com.tngtech.archunit.lang.ArchRule;

@AnalyzeClasses(
    packages = "com.tesseractid.platform",
    importOptions = ImportOption.DoNotIncludeTests.class)
class ArchitectureRulesTest {

  @ArchTest
  static final ArchRule onlyCredentialsModuleMayUseSecretStore =
      noClasses()
          .that()
          .resideOutsideOfPackage("..credentials..")
          .should()
          .dependOnClassesThat()
          .resideInAPackage("org.springframework.vault..")
          .allowEmptyShould(true);

  @ArchTest
  static final ArchRule noFieldInjection =
      noFields()
          .that()
          .areDeclaredInClassesThat()
          .resideInAPackage("com.tesseractid.platform..")
          .should()
          .beAnnotatedWith("org.springframework.beans.factory.annotation.Autowired")
          .allowEmptyShould(true);
}
