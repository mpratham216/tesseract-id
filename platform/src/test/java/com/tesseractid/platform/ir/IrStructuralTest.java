package com.tesseractid.platform.ir;

import static org.assertj.core.api.Assertions.assertThat;

import com.tesseractid.platform.ir.IrContracts.Ref;
import java.util.Map;
import java.util.stream.Stream;
import org.junit.jupiter.api.Test;
import org.junit.jupiter.params.ParameterizedTest;
import org.junit.jupiter.params.provider.Arguments;
import org.junit.jupiter.params.provider.CsvSource;
import org.junit.jupiter.params.provider.MethodSource;
import org.springframework.modulith.ApplicationModule;
import tools.jackson.databind.JsonNode;

/** ADR-0006 rule 5: the hand-written records equal the schemas. */
class IrStructuralTest {

  private static SchemaConformance conformance() {
    return new SchemaConformance(
        IrContracts::type,
        constant -> IrContracts.TREES.readTree(IrContracts.write(constant)).stringValue());
  }

  static Stream<String> commonDefs() {
    return IrContracts.tree("common.json").get("$defs").properties().stream()
        .filter(def -> SchemaConformance.isNamed(def.getValue()))
        .map(Map.Entry<String, JsonNode>::getKey);
  }

  @ParameterizedTest
  @MethodSource("commonDefs")
  void commonTypeMatchesItsDef(String name) {
    SchemaConformance check = conformance();
    check.checkDef(
        IrContracts.resolve("common.json#/$defs/" + name, "common.json"), IrContracts.type(name));
    assertThat(check.differences).isEmpty();
  }

  @Test
  void snapshotMatchesItsSchema() {
    SchemaConformance check = conformance();
    check.checkDef(
        new Ref("snapshot.json", "Snapshot", IrContracts.tree("snapshot.json")),
        IrContracts.type("Snapshot"));
    assertThat(check.differences).isEmpty();
  }

  /** Every named $def of the C1-S5 schema files, whether or not a root reaches it. */
  static Stream<Arguments> areaDefs() {
    return Stream.of("policy", "auth", "domain", "device", "signin", "verdict")
        .map(area -> area + ".json")
        .flatMap(file ->
            IrContracts.tree(file).get("$defs").properties().stream()
                .filter(def -> SchemaConformance.isNamed(def.getValue()))
                .map(def -> Arguments.of(file, def.getKey())));
  }

  @ParameterizedTest(name = "{0} {1}")
  @MethodSource("areaDefs")
  void areaTypeMatchesItsDef(String file, String name) {
    SchemaConformance check = conformance();
    check.checkDef(IrContracts.resolve(file + "#/$defs/" + name, file), IrContracts.type(name));
    assertThat(check.differences).isEmpty();
  }

  @ParameterizedTest
  @CsvSource({"signin.json, SignInBatch", "verdict.json, Verdict"})
  void rootDocumentMatchesItsSchema(String file, String name) {
    SchemaConformance check = conformance();
    check.checkDef(new Ref(file, name, IrContracts.tree(file)), IrContracts.type(name));
    assertThat(check.differences).isEmpty();
  }

  @Test
  void irIsAModuleThatDependsOnNoModule() {
    ApplicationModule module =
        IrContracts.type("package-info").getAnnotation(ApplicationModule.class);
    assertThat(module).isNotNull();
    assertThat(module.allowedDependencies()).isEmpty();
  }
}
