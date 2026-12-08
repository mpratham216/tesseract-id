package com.tesseractid.platform.boundaries;

import static com.tngtech.archunit.lang.syntax.ArchRuleDefinition.noClasses;
import static org.assertj.core.api.Assertions.assertThat;

import com.tngtech.archunit.core.domain.JavaClass;
import com.tngtech.archunit.core.domain.JavaClasses;
import com.tngtech.archunit.core.importer.ClassFileImporter;
import com.tngtech.archunit.core.importer.ImportOption;
import com.tngtech.archunit.lang.ArchRule;
import java.io.IOException;
import java.nio.file.Files;
import java.nio.file.Path;
import java.util.ArrayList;
import java.util.List;
import java.util.function.Function;
import java.util.stream.Stream;
import org.junit.jupiter.api.Test;
import org.junit.jupiter.api.io.TempDir;
import org.junit.jupiter.params.ParameterizedTest;
import org.junit.jupiter.params.provider.Arguments;
import org.junit.jupiter.params.provider.EnumSource;
import org.junit.jupiter.params.provider.MethodSource;
import org.junit.jupiter.params.provider.ValueSource;

/** C2 plan "Module boundaries" rules 2 to 5, and ADR-0008 "egress keeps nothing". */
class ModuleBoundaryRulesTest {

  private static final String ROOT = "com.tesseractid.platform";
  private static final String FIXTURES = "com.tesseractid.archfixtures.mod";

  private static final JavaClasses PRODUCTION =
      new ClassFileImporter()
          .withImportOption(ImportOption.Predefined.DO_NOT_INCLUDE_TESTS)
          .importPackages(ROOT);

  private enum Rule {
    CREDENTIALS_DEPENDENTS(ModuleRules::onlyWormholeDependsOnCredentials),
    EGRESS_DEPENDENTS(ModuleRules::onlyWormholeAndCredentialsDependOnEgress),
    TOKEN_AND_VAULT_CALLERS(ModuleRules::onlyCredentialsUsesTokenEndpointAndVault),
    CLIENT_TYPES(ModuleRules::onlyEgressUsesHttpAndSocketTypes),
    INTERCEPT_CALLERS(ModuleRules::onlyEgressCallsIntercept),
    REQUEST_EXECUTION(ModuleRules::onlyEgressImplementsRequestExecution),
    VENDOR_AUTHORIZER(ModuleRules::onlyCredentialsImplementsVendorAuthorizer),
    PUBLIC_API(ModuleRules::egressPublicApiExposesNoClientType);

    private final Function<String, ArchRule> rule;

    Rule(Function<String, ArchRule> rule) {
      this.rule = rule;
    }
  }

  @ParameterizedTest
  @MethodSource("productionRules")
  void productionCodeObeysTheRule(Rule rule) {
    // without this, every rule would pass on an application that has no egress module
    assertThat(PRODUCTION)
        .extracting(JavaClass::getName)
        .contains(ROOT + ".egress.EgressClients", ROOT + ".egress.EgressResponse");

    rule.rule.apply(ROOT).check(PRODUCTION);
  }

  static Stream<Rule> productionRules() {
    return Stream.of(Rule.values());
  }

  /** The caller rule matches by name, so each name it guards must exist. */
  @Test
  void theGuardedHandlesExistInProduction() {
    assertThat(PRODUCTION.get(ROOT + ".egress.EgressClients").getMethods())
        .extracting(method -> method.getName())
        .contains("tokenEndpoint", "vault", "vaultWrite");
  }

  static Stream<Arguments> badFixtures() {
    return Stream.of(
        bad(Rule.CREDENTIALS_DEPENDENTS, "connectors.BadConnectorUsesCredentials"),
        bad(Rule.EGRESS_DEPENDENTS, "connectors.BadConnectorUsesEgress"),
        bad(Rule.TOKEN_AND_VAULT_CALLERS, "wormhole.BadWormholeCallsVault"),
        bad(Rule.TOKEN_AND_VAULT_CALLERS, "wormhole.BadWormholeCallsVaultWrite"),
        bad(Rule.TOKEN_AND_VAULT_CALLERS, "wormhole.BadWormholeReferencesTokenEndpoint"),
        bad(Rule.CLIENT_TYPES, "connectors.BadJdkHttpClient"),
        bad(Rule.CLIENT_TYPES, "connectors.BadOpenConnection"),
        bad(Rule.CLIENT_TYPES, "connectors.BadOpenStream"),
        bad(Rule.CLIENT_TYPES, "connectors.BadSocket"),
        bad(Rule.CLIENT_TYPES, "connectors.BadSocketFactory"),
        bad(Rule.CLIENT_TYPES, "connectors.BadSocketChannel"),
        bad(Rule.CLIENT_TYPES, "connectors.BadRequestFactory"),
        bad(Rule.CLIENT_TYPES, "connectors.BadRestClient"),
        bad(Rule.CLIENT_TYPES, "connectors.BadRestTemplate"),
        bad(Rule.CLIENT_TYPES, "credentials.BadBrokerOwnsHttp"),
        bad(Rule.CLIENT_TYPES, "connectors.BadEngineClient"),
        bad(Rule.CLIENT_TYPES, "verification.BadSecondHttpClient"),
        bad(Rule.INTERCEPT_CALLERS, "wormhole.BadWormholeIntercepts"),
        bad(Rule.INTERCEPT_CALLERS, "credentials.BadBrokerIntercepts"),
        bad(Rule.REQUEST_EXECUTION, "wormhole.BadWormholeExecution"),
        bad(Rule.VENDOR_AUTHORIZER, "wormhole.BadWormholeAuthorizer"),
        bad(Rule.PUBLIC_API, "egress.BadApiReturnsRestClient"),
        bad(Rule.PUBLIC_API, "egress.BadApiTakesHttpClient"),
        bad(Rule.PUBLIC_API, "egress.BadApiGenericJdkResponse"),
        bad(Rule.PUBLIC_API, "egress.BadApiExposesSpringResponse"));
  }

  private static Arguments bad(Rule rule, String fixture) {
    return Arguments.of(rule, fixture);
  }

  @ParameterizedTest(name = "{0} fails for {1}")
  @MethodSource("badFixtures")
  void theRuleCanFail(Rule rule, String fixture) throws Exception {
    // the offender, plus the stand-ins it may refer to
    JavaClasses classes =
        new ClassFileImporter()
            .importClasses(
                load(fixture), load("egress.EgressClients"), load("credentials.VendorAuthorizer"));

    var result = rule.rule.apply(FIXTURES).evaluate(classes);

    assertThat(result.hasViolation()).isTrue();
    assertThat(result.getFailureReport().toString()).contains(fixture.split("\\.")[1]);
  }

  /** Control: no rule is simply always failing. */
  @ParameterizedTest(name = "{0} accepts the allowed fixtures")
  @EnumSource(Rule.class)
  void theRuleAcceptsAllowedCode(Rule rule) throws Exception {
    JavaClasses classes =
        new ClassFileImporter()
            .importClasses(
                load("egress.EgressClients"),
                load("egress.GoodTransport"),
                load("egress.GoodPublicApi"),
                load("credentials.VendorAuthorizer"),
                load("credentials.GoodBroker"),
                load("credentials.GoodBroker$Authorizer"),
                load("wormhole.GoodWormhole"),
                load("verification.HttpEngineClient"));

    var result = rule.rule.apply(FIXTURES).evaluate(classes);

    assertThat(result.hasViolation()).as(result.getFailureReport().toString()).isFalse();
  }

  private static Class<?> load(String fixture) throws ClassNotFoundException {
    return Class.forName(FIXTURES + "." + fixture);
  }

  // --- VS-A1 test 11: the engine channel (ADR-0010) -------------------------------

  @Test
  void theEngineAdapterExistsAndVerificationAvoidsTheVendorModules() {
    assertThat(PRODUCTION)
        .extracting(JavaClass::getName)
        .contains(ROOT + ".verification.HttpEngineClient");

    noClasses()
        .that()
        .resideInAPackage(ROOT + ".verification..")
        .should()
        .dependOnClassesThat()
        .resideInAnyPackage(ROOT + ".egress..", ROOT + ".credentials..", ROOT + ".wormhole..")
        .check(PRODUCTION);
  }

  // --- egress keeps nothing between exchanges --------------------------------

  @Test
  void productionEgressKeepsNothingBetweenExchanges() throws Exception {
    List<String> violations = new ArrayList<>();
    int checked = 0;
    for (JavaClass type : PRODUCTION) {
      if (type.getPackageName().startsWith(ROOT + ".egress")) {
        Class<?> loaded = Class.forName(type.getName(), false, getClass().getClassLoader());
        violations.addAll(ModuleRules.keptState(ROOT, loaded));
        checked++;
      }
    }

    assertThat(checked).as("egress classes checked").isPositive();
    assertThat(violations).isEmpty();
  }

  @ParameterizedTest
  @ValueSource(
      strings = {
        "KeepsAtomicReference",
        "KeepsThreadLocal",
        "KeepsMap",
        "KeepsByteBuffer",
        "KeepsByteArray",
        "KeepsCharArray",
        "KeepsPerExchangeType",
        "KeepsMutableField",
        "KeepsStaticString"
      })
  void theKeptStateRuleCanFail(String fixture) throws Exception {
    assertThat(ModuleRules.keptState(FIXTURES, load("egress." + fixture))).hasSize(1);
  }

  @Test
  void theKeptStateRuleAcceptsTheAllowedFieldKinds() throws Exception {
    assertThat(ModuleRules.keptState(FIXTURES, load("egress.GoodStateless"))).isEmpty();
  }

  // --- rule 4: Vault settings ------------------------------------------------

  private static final Path MAIN = Path.of("src", "main");

  @Test
  void productionVaultSettingsStayInTheirModules() throws IOException {
    assertThat(ModuleRules.vaultSettingViolations(MAIN)).isEmpty();
  }

  @Test
  void egressReadsTheVaultAddressSetting() throws IOException {
    Path egress = MAIN.resolve("java/com/tesseractid/platform/egress");
    assertThat(egress).isDirectory();
    try (Stream<Path> files = Files.walk(egress)) {
      assertThat(files.filter(Files::isRegularFile))
          .anySatisfy(file ->
              assertThat(Files.readString(file)).containsPattern("tesseract\\.vault|VAULT_ADDR"));
    }
  }

  @ParameterizedTest
  @ValueSource(
      strings = {
        "wormhole|@Value(\"${tesseract.vault.token}\") String t;",
        "egress|String t = System.getenv(\"VAULT_TOKEN\");",
        "system|@Value(\"${tesseract.vault.address}\") String a;",
        "credentials|String a = System.getenv(\"VAULT_ADDR\");",
        "snapshots|@ConfigurationProperties(\"tesseract.vault\") record V() {}"
      })
  void theVaultSettingScanCanFail(String moduleAndSource, @TempDir Path main) throws IOException {
    String[] parts = moduleAndSource.split("\\|");
    writeSource(main, parts[0], parts[1]);

    assertThat(ModuleRules.vaultSettingViolations(main)).isNotEmpty();
  }

  @Test
  void theVaultSettingScanAcceptsTheAllowedPlaces(@TempDir Path main) throws IOException {
    writeSource(main, "credentials", "@Value(\"${tesseract.vault.token}\") String t;");
    writeSource(main, "egress", "String a = \"tesseract.vault.address\", h = \"X-Vault-Token\";");
    Files.createDirectories(main.resolve("resources"));
    Files.writeString(
        main.resolve("resources/application.yml"), "a: ${VAULT_ADDR}\nt: ${VAULT_TOKEN}\n");

    assertThat(ModuleRules.vaultSettingViolations(main)).isEmpty();
  }

  // --- rule 5: SQL names only its own schema ---------------------------------

  @Test
  void productionSqlNamesOnlyItsOwnSchema() {
    assertThat(ModuleRules.foreignSchemaViolations(MAIN)).isEmpty();
  }

  @ParameterizedTest
  @ValueSource(
      strings = {
        "wormhole|String q = \"select * from audit.vendor_call\";",
        "snapshots|String q = \"insert into audit.vendor_call values (1)\";",
        "audit|String q = \"select 1 from audit.a join snapshots.snapshot s on true\";",
        "audit|String q = \"update \" + \"snapshots.sync_run set x = 1\";",
        "system|String q = \"\"\"\n    DELETE FROM\n      snapshots.snapshot\n    \"\"\";"
      })
  void theSchemaScanCanFail(String moduleAndSource, @TempDir Path main) throws IOException {
    String[] parts = moduleAndSource.split("\\|", 2);
    writeSource(main, parts[0], parts[1]);

    assertThat(ModuleRules.foreignSchemaViolations(main)).isNotEmpty();
  }

  @Test
  void theSchemaScanAcceptsAModulesOwnSchema(@TempDir Path main) throws IOException {
    writeSource(main, "audit", "String q = \"insert into audit.vendor_call values (1)\";");
    writeSource(main, "wormhole", "String operation = \"snapshots.read\";");

    assertThat(ModuleRules.foreignSchemaViolations(main)).isEmpty();
  }

  private static void writeSource(Path main, String module, String body) throws IOException {
    Path dir = main.resolve("java/com/tesseractid/platform/" + module);
    Files.createDirectories(dir);
    Files.writeString(dir.resolve("Fixture.java"), "class Fixture {\n  " + body + "\n}\n");
  }
}
