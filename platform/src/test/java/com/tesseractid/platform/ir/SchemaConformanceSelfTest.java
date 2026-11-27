package com.tesseractid.platform.ir;

import static org.assertj.core.api.Assertions.assertThat;
import static org.assertj.core.api.Assertions.assertThatThrownBy;

import com.tesseractid.platform.ir.IrContracts.Ref;
import java.util.List;
import java.util.Optional;
import java.util.Set;
import org.junit.jupiter.api.Test;
import org.junit.jupiter.params.ParameterizedTest;
import org.junit.jupiter.params.provider.ValueSource;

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
            constant -> ((Enum<?>) constant).name(),
            Set.of());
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

  @Test
  void enumConstantsAreCompared() {
    String mode = "{\"type\": \"string\", \"enum\": [\"off\", \"on\"]}";
    assertThat(differences(mode, "Mode", Mode.class)).isEmpty();
    assertThat(differences(mode, "ExtraConstant", ExtraConstant.class)).isNotEmpty();
  }
}
