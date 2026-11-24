package spike;

import static com.tngtech.archunit.lang.syntax.ArchRuleDefinition.classes;
import static org.assertj.core.api.Assertions.assertThatThrownBy;

import com.tngtech.archunit.core.importer.ClassFileImporter;
import com.tngtech.archunit.lang.ArchRule;
import org.junit.jupiter.api.Test;
import org.springframework.modulith.core.ApplicationModules;

class ArchTest {
  static ArchRule rule(String root) {
    return classes()
        .that()
        .resideInAPackage(root + ".credentials..")
        .should()
        .onlyBeAccessed()
        .byClassesThat()
        .resideInAnyPackage(root + ".credentials..", root + ".connectors..");
  }

  @Test
  void okTreePasses() {
    rule("spike.ok").check(new ClassFileImporter().importPackages("spike.ok"));
    ApplicationModules.of(spike.ok.OkApp.class).verify();
  }

  @Test
  void badTreeCaughtByArchUnit() {
    assertThatThrownBy(
            () -> rule("spike.bad").check(new ClassFileImporter().importPackages("spike.bad")))
        .satisfies(e -> System.out.println("ARCHUNIT bad: " + e.getMessage().lines().limit(3).toList()))
        .hasMessageContaining("rogue");
  }

  @Test
  void modulithCatchesRogueOnlyIfItDeclaresAllowedDependencies() {
    assertThatThrownBy(() -> ApplicationModules.of(spike.bad.BadApp.class).verify())
        .satisfies(e -> System.out.println("MODULITH bad: " + e.getMessage().lines().limit(3).toList()));
  }
}
