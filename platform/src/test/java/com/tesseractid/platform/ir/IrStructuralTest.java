package com.tesseractid.platform.ir;

import static org.assertj.core.api.Assertions.assertThat;

import com.tesseractid.platform.ir.IrContracts.Ref;
import java.util.Map;
import java.util.stream.Stream;
import org.junit.jupiter.api.Test;
import org.junit.jupiter.params.ParameterizedTest;
import org.junit.jupiter.params.provider.MethodSource;
import org.springframework.modulith.ApplicationModule;
import tools.jackson.databind.JsonNode;

/** ADR-0006 rule 5: the hand-written records equal the schemas. */
class IrStructuralTest {

  private static SchemaConformance conformance() {
    return new SchemaConformance(
        IrContracts::type,
        constant -> IrContracts.TREES.readTree(IrContracts.write(constant)).stringValue(),
        IrContracts.PENDING);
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

  @Test
  void irIsAModuleThatDependsOnNoModule() {
    ApplicationModule module =
        IrContracts.type("package-info").getAnnotation(ApplicationModule.class);
    assertThat(module).isNotNull();
    assertThat(module.allowedDependencies()).isEmpty();
  }
}
