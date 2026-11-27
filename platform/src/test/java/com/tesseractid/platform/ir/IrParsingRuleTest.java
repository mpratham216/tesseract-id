package com.tesseractid.platform.ir;

import static com.tngtech.archunit.lang.syntax.ArchRuleDefinition.noClasses;
import static org.assertj.core.api.Assertions.assertThat;

import com.tngtech.archunit.base.DescribedPredicate;
import com.tngtech.archunit.core.domain.JavaAccess;
import com.tngtech.archunit.core.domain.JavaClass;
import com.tngtech.archunit.core.domain.JavaClasses;
import com.tngtech.archunit.core.domain.properties.HasParameterTypes;
import com.tngtech.archunit.core.importer.ClassFileImporter;
import com.tngtech.archunit.core.importer.ImportOption;
import com.tngtech.archunit.lang.ArchRule;
import java.io.InputStream;
import java.io.Reader;
import java.io.StringReader;
import java.util.Set;
import java.util.function.Function;
import org.junit.jupiter.api.Test;
import org.junit.jupiter.params.ParameterizedTest;
import org.junit.jupiter.params.provider.ValueSource;
import tools.jackson.databind.JsonNode;
import tools.jackson.databind.json.JsonMapper;

/**
 * IR documents are parsed from bytes only: a String has already been decoded, so the UTF-8 check is
 * lost.
 */
class IrParsingRuleTest {

  private static final Set<String> PARSERS =
      Set.of("readTree", "readValue", "readValues", "createParser");
  private static final Set<String> TEXT_INPUTS =
      Set.of(
          String.class.getName(),
          CharSequence.class.getName(),
          Reader.class.getName(),
          char[].class.getName());

  private static final DescribedPredicate<JavaAccess<?>> PARSES_TEXT =
      DescribedPredicate.describe(
          "a Jackson parse of text rather than byte[] or InputStream",
          access ->
              access.getTargetOwner().getPackageName().startsWith("tools.jackson.")
                  && PARSERS.contains(access.getTarget().getName())
                  && access.getTarget() instanceof HasParameterTypes target
                  && target.getRawParameterTypes().stream()
                      .map(JavaClass::getName)
                      .anyMatch(TEXT_INPUTS::contains));

  private static final ArchRule RULE =
      noClasses()
          .that()
          .resideInAPackage(IrContracts.PACKAGE + "..")
          .should()
          .accessTargetWhere(PARSES_TEXT);

  /** Fails while the package has no production class: ArchUnit refuses an empty rule. */
  @Test
  void productionIrNeverParsesText() {
    JavaClasses production =
        new ClassFileImporter()
            .withImportOption(ImportOption.Predefined.DO_NOT_INCLUDE_TESTS)
            .importPackages(IrContracts.PACKAGE);
    RULE.check(production);
  }

  static class TreeFromString {
    JsonNode parse(JsonMapper mapper, String json) {
      return mapper.readTree(json);
    }
  }

  static class ValueFromString {
    Object parse(JsonMapper mapper, String json) {
      return mapper.readerFor(Object.class).readValue(json);
    }
  }

  static class ParserFromReader {
    Object parse(JsonMapper mapper, String json) {
      return mapper.createParser(new StringReader(json));
    }
  }

  static class MethodReference {
    Function<String, JsonNode> parse(JsonMapper mapper) {
      return mapper::readTree;
    }
  }

  static class FromBytesAndStream {
    Object parse(JsonMapper mapper, byte[] json, InputStream stream) {
      mapper.readTree(json);
      return mapper.readValue(stream, Object.class);
    }
  }

  @ParameterizedTest
  @ValueSource(
      classes = {
        TreeFromString.class,
        ValueFromString.class,
        ParserFromReader.class,
        MethodReference.class
      })
  void theRuleDetectsATextParse(Class<?> wrong) {
    assertThat(RULE.evaluate(new ClassFileImporter().importClasses(wrong)).hasViolation()).isTrue();
  }

  @Test
  void theRuleAllowsBytesAndStreams() {
    assertThat(
            RULE.evaluate(new ClassFileImporter().importClasses(FromBytesAndStream.class))
                .hasViolation())
        .isFalse();
  }
}
