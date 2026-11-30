package com.tesseractid.platform.ir;

import static org.assertj.core.api.Assertions.assertThat;
import static org.assertj.core.api.Assertions.assertThatThrownBy;

import com.tesseractid.platform.ir.IrContracts.Ref;
import java.util.HashSet;
import java.util.List;
import java.util.Optional;
import org.junit.jupiter.api.Test;
import org.junit.jupiter.params.ParameterizedTest;
import org.junit.jupiter.params.provider.CsvSource;
import org.junit.jupiter.params.provider.ValueSource;
import tools.jackson.databind.JsonNode;

/** The structural check itself, on deliberately wrong records (C1-S4a acceptance criterion). */
class SchemaConformanceSelfTest {

  private static final String SCHEMA =
      """
      {"type": "object",
       "properties": {
         "flag": {"type": "boolean"},
         "names": {"type": "array", "items": {"type": "string"}},
         "note": {"type": "string"}},
       "required": ["flag", "names"]}
      """;

  record Good(Boolean flag, List<String> names, Optional<String> note) {}

  record BooleanAsObject(Object flag, List<String> names, Optional<String> note) {}

  record StringsAsObjects(Boolean flag, List<Object> names, Optional<String> note) {}

  record RawList(Boolean flag, @SuppressWarnings("rawtypes") List names, Optional<String> note) {}

  record WildcardList(Boolean flag, List<?> names, Optional<String> note) {}

  record Renamed(Boolean flags, List<String> names, Optional<String> note) {}

  record Added(Boolean flag, List<String> names, Optional<String> note, String extra) {}

  record Removed(Boolean flag, List<String> names) {}

  record OptionalMadeRequired(Boolean flag, List<String> names, String note) {}

  record RequiredMadeOptional(Optional<Boolean> flag, List<String> names, Optional<String> note) {}

  record WrongOptionalType(Boolean flag, List<String> names, Optional<Object> note) {}

  sealed interface Shape {
    record Exact(Boolean value) implements Shape {}

    record Other() implements Shape {}
  }

  sealed interface ExtraArm {
    record Exact(Boolean value) implements ExtraArm {}

    record Other() implements ExtraArm {}
  }

  enum Mode {
    on,
    off
  }

  enum ExtraConstant {
    on,
    off,
    auto
  }

  private static List<String> differences(String schema, String name, Class<?> type) {
    SchemaConformance check =
        new SchemaConformance(
            n -> {
              try {
                return Class.forName(SchemaConformanceSelfTest.class.getName() + "$" + n);
              } catch (ClassNotFoundException e) {
                throw new AssertionError(e);
              }
            },
            constant -> ((Enum<?>) constant).name());
    check.checkDef(new Ref("inline", name, IrContracts.TREES.readTree(schema)), type);
    return check.differences;
  }

  @Test
  void aMatchingRecordHasNoDifference() {
    assertThat(differences(SCHEMA, "Good", Good.class)).isEmpty();
  }

  @ParameterizedTest
  @ValueSource(
      classes = {
        BooleanAsObject.class,
        StringsAsObjects.class,
        RawList.class,
        WildcardList.class,
        Renamed.class,
        Added.class,
        Removed.class,
        OptionalMadeRequired.class,
        RequiredMadeOptional.class,
        WrongOptionalType.class
      })
  void aWrongRecordIsDetected(Class<?> wrong) {
    assertThat(differences(SCHEMA, "Wrong", wrong)).isNotEmpty();
  }

  @Test
  void missingAndExtraUnionArmsAreDetected() {
    String exact =
        """
        {"type": "object", "properties": {"kind": {"const": "exact"},
          "value": {"type": "boolean"}}, "required": ["kind", "value"]}
        """;
    String other =
        """
        {"type": "object", "properties": {"kind": {"const": "other"}}, "required": ["kind"]}
        """;
    String third = other.replace("\"other\"", "\"third\"");
    String both = "{\"oneOf\": [" + exact + "," + other + "]}";
    assertThat(differences(both, "Shape", Shape.class)).isEmpty();
    assertThat(differences("{\"oneOf\": [" + exact + "]}", "ExtraArm", ExtraArm.class))
        .isNotEmpty();
    // the schema has an arm with no type at all
    assertThatThrownBy(() ->
            differences(
                "{\"oneOf\": [" + exact + "," + other + "," + third + "]}", "Shape", Shape.class))
        .hasRootCauseInstanceOf(ClassNotFoundException.class);
  }

  // --- inline object properties (C1-S5: targets, context, observed) -----------

  private static final String NESTING =
      """
      {"type": "object",
       "properties": {"targets": {"type": "object",
         "properties": {"names": {"type": "array", "items": {"type": "string"}}},
         "required": ["names"]}},
       "required": ["targets"]}
      """;

  record Nest(Nest.Targets targets) {
    record Targets(List<String> names) {}
  }

  record WrongElement(WrongElement.Targets targets) {
    record Targets(List<Object> names) {}
  }

  record ExtraComponent(ExtraComponent.Targets targets) {
    record Targets(List<String> names, String extra) {}
  }

  record NotARecord(NotARecord.Targets targets) {
    static final class Targets {}
  }

  record Untyped(Object targets) {
    record Targets(List<String> names) {}
  }

  @Test
  void aMatchingNestedRecordHasNoDifference() {
    assertThat(differences(NESTING, "Nest", Nest.class)).isEmpty();
  }

  @ParameterizedTest
  @ValueSource(
      classes = {WrongElement.class, ExtraComponent.class, NotARecord.class, Untyped.class})
  void aWrongNestedRecordIsDetected(Class<?> wrong) {
    assertThat(differences(NESTING, wrong.getSimpleName(), wrong)).isNotEmpty();
  }

  // --- referenced element types (C1-S5: Snapshot arrays, List<Method>) --------

  private static final String REFS =
      """
      {"type": "object",
       "properties": {
         "methods": {"type": "array", "items": {"$ref": "auth.json#/$defs/Method"}}},
       "required": ["methods"]}
      """;

  record MethodsAsStrings(List<String> methods) {}

  record MethodsAsJson(List<JsonNode> methods) {}

  @ParameterizedTest
  @ValueSource(classes = {MethodsAsStrings.class, MethodsAsJson.class})
  void anUntypedReferencedElementIsDetected(Class<?> wrong) {
    SchemaConformance check =
        new SchemaConformance(n -> Mode.class, constant -> ((Enum<?>) constant).name());
    check.checkDef(new Ref("inline", "Wrong", IrContracts.TREES.readTree(REFS)), wrong);
    assertThat(check.differences).anyMatch(d -> d.contains("methods[]"));
  }

  // --- inline enum values (a String component, so only reading can check) -----

  private static final String INLINE_ENUM =
      """
      {"type": "object",
       "properties": {"mode": {"type": "string", "enum": ["off", "on"]}},
       "required": ["mode"]}
      """;

  record ExactMode(String mode) {
    ExactMode {
      Checks.oneOf(mode, "mode", "off", "on");
    }
  }

  record AnyMode(String mode) {}

  record MissingMode(String mode) {
    MissingMode {
      Checks.oneOf(mode, "mode", "on");
    }
  }

  @ParameterizedTest
  @CsvSource({"ExactMode, true", "AnyMode, false", "MissingMode, false"})
  void inlineEnumValuesAreChecked(String name, boolean right) throws ClassNotFoundException {
    Class<?> type = Class.forName(getClass().getName() + "$" + name);
    List<String> wrong =
        InlineEnums.violations(
            new Ref("inline", name, IrContracts.TREES.readTree(INLINE_ENUM)),
            IrContracts.TREES.readTree("{\"mode\": \"on\"}"),
            type,
            new HashSet<>());
    assertThat(wrong.isEmpty()).isEqualTo(right);
  }

  @Test
  void enumConstantsAreCompared() {
    String mode = "{\"type\": \"string\", \"enum\": [\"off\", \"on\"]}";
    assertThat(differences(mode, "Mode", Mode.class)).isEmpty();
    assertThat(differences(mode, "ExtraConstant", ExtraConstant.class)).isNotEmpty();
  }
}
