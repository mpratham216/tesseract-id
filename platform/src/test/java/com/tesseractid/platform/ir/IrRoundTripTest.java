package com.tesseractid.platform.ir;

import static org.assertj.core.api.Assertions.assertThat;

import com.tesseractid.platform.ir.IrContracts.Ref;
import java.net.URLEncoder;
import java.nio.charset.StandardCharsets;
import java.util.ArrayList;
import java.util.HashSet;
import java.util.LinkedHashSet;
import java.util.List;
import java.util.Map;
import java.util.Objects;
import java.util.Random;
import java.util.Set;
import java.util.function.Function;
import java.util.stream.Stream;
import org.junit.jupiter.api.Test;
import org.junit.jupiter.params.ParameterizedTest;
import org.junit.jupiter.params.provider.Arguments;
import org.junit.jupiter.params.provider.CsvSource;
import org.junit.jupiter.params.provider.MethodSource;
import org.junit.jupiter.params.provider.ValueSource;
import tools.jackson.databind.JsonNode;
import tools.jackson.databind.node.ArrayNode;
import tools.jackson.databind.node.ObjectNode;
import tools.jackson.databind.node.StringNode;

/** C1 plan section 9: round trip, hand-written negatives and golden mutants. */
class IrRoundTripTest {

  private static final String MINIMAL = "golden/snapshot-minimal.json";
  private static final List<String> SNAPSHOTS =
      List.of(
          MINIMAL,
          "golden/snapshot-directory.json",
          "golden/snapshot-full.json",
          "golden/snapshot-approximated.json");
  private static final Map<String, String> ROOT_TYPES =
      Map.of(
          "snapshot.json", "Snapshot",
          "common.json#/$defs/SnapshotRef", "SnapshotRef",
          "signin.json", "SignInBatch",
          "verdict.json", "Verdict");
  private static final List<String> SCHEMA_FILES =
      Stream.of(
              "common",
              "directory",
              "policy",
              "auth",
              "domain",
              "device",
              "signin",
              "verdict",
              "snapshot")
          .map(name -> name + ".json")
          .toList();

  /** A valid document, the Java type (by simple name) that reads it, and its schema. */
  record Document(String type, Ref schema, JsonNode json) {
    @Override
    public String toString() {
      String text = json.toString();
      return type + " " + text.substring(0, Math.min(80, text.length()));
    }
  }

  static Stream<Document> goldens() {
    return Stream.of(
            SNAPSHOTS.stream().map(path -> golden("snapshot.json", path)),
            Stream.of("golden/signin-batch.json", "golden/signin-batch-incomplete.json")
                .map(path -> golden("signin.json", path)),
            Stream.of("pass", "fail", "risk")
                .map(arm -> golden("verdict.json", "golden/verdict-" + arm + ".json")),
            Stream.of(golden("common.json#/$defs/SnapshotRef", "golden/snapshot-ref.json")))
        .flatMap(Function.identity());
  }

  private static Document golden(String root, String path) {
    String type = ROOT_TYPES.get(root);
    Ref schema =
        root.contains("#")
            ? IrContracts.resolve(root, root)
            : new Ref(root, type, IrContracts.tree(root));
    return new Document(type, schema, IrContracts.tree(path));
  }

  /** Every distinct value of a named $def anywhere in the goldens, inside entities too. */
  static Set<Document> fragments() {
    Set<Document> found = new LinkedHashSet<>();
    goldens().forEach(g -> collect(g.schema(), g.json(), found));
    return found;
  }

  private static void collect(Ref schema, JsonNode value, Set<Document> found) {
    JsonNode node = schema.node();
    if (node.has("$ref")) {
      Ref target = IrContracts.resolve(node.get("$ref").stringValue(), schema.file());
      if (SchemaConformance.isNamed(target.node()) && !target.node().has("enum")) {
        found.add(new Document(target.name(), target, value));
      }
      collect(target, value, found);
    } else if (node.has("oneOf")) {
      Ref arm = arm(schema, value);
      if (arm.node().has("$ref")) {
        // a referenced arm is exercised through its union, not as a document of its own
        arm = IrContracts.resolve(arm.node().get("$ref").stringValue(), arm.file());
      }
      collect(arm, value, found);
    } else if (value.isObject()) {
      for (Map.Entry<String, JsonNode> property : value.properties()) {
        collect(
            child(schema, node.get("properties").get(property.getKey())),
            property.getValue(),
            found);
      }
    } else if (value.isArray()) {
      value.forEach(item -> collect(child(schema, node.get("items")), item, found));
    }
  }

  private static Ref child(Ref parent, JsonNode node) {
    return new Ref(parent.file(), "", node);
  }

  /** The oneOf branch whose const properties the value carries (as written, maybe a $ref). */
  static Ref arm(Ref union, JsonNode value) {
    for (JsonNode branch : union.node().get("oneOf")) {
      JsonNode resolved =
          branch.has("$ref")
              ? IrContracts.resolve(branch.get("$ref").stringValue(), union.file()).node()
              : branch;
      boolean matches =
          resolved.get("properties").properties().stream()
              .filter(p -> p.getValue().has("const"))
              .allMatch(p -> p.getValue().get("const").equals(value.get(p.getKey())));
      if (matches) {
        return child(union, branch);
      }
    }
    throw new AssertionError("no arm of " + union.name() + " for " + value);
  }

  private static void assertRoundTrip(String type, JsonNode json) {
    Object value = IrContracts.read(IrContracts.bytes(json), IrContracts.type(type));
    assertThat(IrContracts.type(type).isInstance(value)).isTrue();
    // JsonNode equality is type-strict: 1, 1.0, "1" and true all differ
    assertThat(IrContracts.TREES.readTree(IrContracts.write(value))).isEqualTo(json);
  }

  private static boolean rejects(String json, String type) {
    return IrContracts.rejects(json.getBytes(StandardCharsets.UTF_8), IrContracts.type(type));
  }

  private static String minimal() {
    return new String(IrContracts.bytes(MINIMAL), StandardCharsets.UTF_8);
  }

  // --- round trip -------------------------------------------------------------

  @ParameterizedTest
  @MethodSource("goldens")
  void goldenRoundTrips(Document golden) {
    assertRoundTrip(golden.type(), golden.json());
  }

  @ParameterizedTest
  @MethodSource("fragments")
  void namedTypeValueRoundTrips(Document fragment) {
    assertRoundTrip(fragment.type(), fragment.json());
  }

  @Test
  void fragmentsCoverEveryNamedObjectAndUnion() {
    // only ever referenced as an arm of a union, so exercised through it
    Set<String> armOnly = Set.of("Approximated", "All", "None", "IdMember");
    Set<String> expected = new LinkedHashSet<>();
    for (String file : SCHEMA_FILES) {
      for (Map.Entry<String, JsonNode> def : IrContracts.tree(file).path("$defs").properties()) {
        if (SchemaConformance.isNamed(def.getValue())
            && !def.getValue().has("enum")
            && !armOnly.contains(def.getKey())) {
          expected.add(def.getKey());
        }
      }
    }
    // SnapshotRef is only ever a root document, so the goldens count too
    assertThat(mutationTargets()).extracting(Document::type).containsAll(expected);
  }

  @Test
  void anAbsentOptionalStaysAbsent() {
    assertRoundTrip(
        "Coverage",
        IrContracts.TREES
            .createObjectNode()
            .put("tenant", "entra/contoso-fictional")
            .put("entityType", "groupMembership")
            .put("kind", "complete"));
  }

  /** Seeded, not jqwik (C2 D8). */
  @Test
  void anyPercentEncodedEntityIdRoundTrips() {
    long seed = new Random().nextLong();
    Random random = new Random(seed);
    for (int run = 0; run < 200; run++) {
      StringBuilder raw = new StringBuilder();
      for (int i = random.nextInt(20) + 1; i > 0; i--) {
        int point = random.nextInt(random.nextBoolean() ? 128 : 0x11000);
        raw.appendCodePoint(Character.getType(point) == Character.SURROGATE ? 'é' : point);
      }
      String segment =
          URLEncoder.encode(raw.toString(), StandardCharsets.UTF_8)
              .replace("+", "%20")
              .replace("*", "%2A");
      ObjectNode fact = IrContracts.TREES.createObjectNode().put("kind", "exact");
      fact.put("value", "entra/" + segment + "/user/" + segment);
      try {
        assertRoundTrip("FactEntityId", fact);
      } catch (RuntimeException | AssertionError e) {
        throw new AssertionError("seed " + seed + " value " + fact, e);
      }
    }
  }

  // --- hand-written negatives ---------------------------------------------------

  static Stream<Arguments> negatives() {
    return IrContracts.tree("invalid/index.json")
        .valueStream()
        // contract stage: Python only (section 9)
        .filter(e -> !e.get("stage").stringValue().equals("contract"))
        .map(e ->
            Arguments.of(
                e.get("file").stringValue(),
                Objects.requireNonNull(ROOT_TYPES.get(e.get("root").stringValue())),
                e));
  }

  @ParameterizedTest(name = "{0}")
  @MethodSource("negatives")
  void negativeIsRejected(String file, String type, JsonNode entry) {
    byte[] json = IrContracts.bytes("invalid/" + file);
    assertThat(IrContracts.rejects(json, IrContracts.type(type))).as(file).isTrue();
    if (entry.get("stage").stringValue().equals("schema")) {
      // repairing the one named defect is accepted, so it was rejected for that reason
      JsonNode repaired = IrContracts.TREES.readTree(json);
      repair(repaired, entry.get("fix"));
      assertRoundTrip(type, repaired);
    }
  }

  private static void repair(JsonNode document, JsonNode fix) {
    String pointer = fix.get("pointer").stringValue();
    int slash = pointer.lastIndexOf('/');
    apply(
        document,
        new Mutant(pointer.substring(0, slash), pointer.substring(slash + 1), fix.get("value")));
  }

  /** The parser stage covers the whole document, also inside entity arrays. */
  @ParameterizedTest
  @ValueSource(
      strings = {
        "1.0",
        "1e0",
        "NaN",
        "Infinity",
        "-Infinity",
        "9007199254740993",
        "-9007199254740993",
        "null",
        "{\"a\":1,\"a\":1}",
        "{\"a\":null}"
      })
  void outOfFormTokenInsideAnEntityArrayIsRejected(String token) {
    String bad = minimal().replace("\"devices\": []", "\"devices\": [" + token + "]");
    assertThat(bad).isNotEqualTo(minimal());
    assertThat(rejects(bad, "Snapshot")).isTrue();
  }

  @ParameterizedTest
  @ValueSource(strings = {"", "  ", "null", "[]", "\"x\"", "1", "true", "{}", "{"})
  void aDocumentThatIsNotTheRootObjectIsRejected(String json) {
    assertThat(rejects(json, "Snapshot")).isTrue();
  }

  @Test
  void anotherEncodingThanUtf8IsRejected() {
    byte[] utf16 = minimal().getBytes(StandardCharsets.UTF_16LE);
    assertThat(IrContracts.rejects(utf16, IrContracts.type("Snapshot"))).isTrue();
  }

  // --- mutants of the goldens ---------------------------------------------------

  static Stream<Document> mutationTargets() {
    return Stream.concat(goldens(), fragments().stream());
  }

  /**
   * Section 9 item 3 (remove a required property, add an unknown one, set one to null), plus: no
   * type coercion, no empty array under minItems, no string outside its pattern, enum or const
   * (each refuses a trailing newline).
   */
  @ParameterizedTest
  @MethodSource("mutationTargets")
  void everyMutantIsRejected(Document target) {
    assertRoundTrip(target.type(), target.json()); // or "rejected" would prove nothing
    Class<?> type = IrContracts.type(target.type());
    List<Mutant> mutants = new ArrayList<>();
    mutate(target.schema(), target.json(), "", mutants);
    assertThat(mutants).isNotEmpty();
    assertThat(mutants)
        .filteredOn(mutant -> {
          JsonNode copy = target.json().deepCopy();
          apply(copy, mutant);
          return !IrContracts.rejects(IrContracts.bytes(copy), type);
        })
        .as("mutants the reader accepted")
        .isEmpty();
  }

  /** Sets (or, with a null replacement, removes) one member of the node at {@code parent}. */
  record Mutant(String parent, String member, JsonNode replacement) {}

  private static void apply(JsonNode document, Mutant mutant) {
    JsonNode parent = document.at(mutant.parent());
    if (parent instanceof ArrayNode array) {
      array.set(Integer.parseInt(mutant.member()), mutant.replacement());
    } else if (mutant.replacement() == null) {
      ((ObjectNode) parent).remove(mutant.member());
    } else {
      ((ObjectNode) parent).set(mutant.member(), mutant.replacement());
    }
  }

  private static void mutate(Ref schema, JsonNode value, String pointer, List<Mutant> mutants) {
    JsonNode node = schema.node();
    if (node.has("$ref")) {
      Ref target = IrContracts.resolve(node.get("$ref").stringValue(), schema.file());
      mutate(target, value, pointer, mutants);
    } else if (node.has("oneOf")) {
      mutate(arm(schema, value), value, pointer, mutants);
    } else if (value.isObject()) {
      mutants.add(new Mutant(pointer, "unexpected", IrContracts.TREES.readTree("true")));
      List<String> required =
          node.get("required").valueStream().map(JsonNode::stringValue).toList();
      for (Map.Entry<String, JsonNode> property : value.properties()) {
        String name = property.getKey();
        JsonNode declared = node.get("properties").get(name);
        if (required.contains(name)) {
          mutants.add(new Mutant(pointer, name, null));
        }
        wrongValues(property.getValue())
            .forEach(wrong -> mutants.add(new Mutant(pointer, name, wrong)));
        if (declared.has("minItems")) {
          mutants.add(new Mutant(pointer, name, IrContracts.TREES.createArrayNode()));
        }
        mutate(child(schema, declared), property.getValue(), pointer + "/" + name, mutants);
      }
    } else if (value.isArray()) {
      JsonNode items = node.get("items");
      for (int i = 0; i < value.size(); i++) {
        String index = Integer.toString(i);
        wrongValues(value.get(i)).forEach(wrong -> mutants.add(new Mutant(pointer, index, wrong)));
        mutate(child(schema, items), value.get(i), pointer + "/" + i, mutants);
      }
    }
  }

  /** Null, other JSON types (including what a lenient mapper would coerce) and a newline. */
  private static List<JsonNode> wrongValues(JsonNode original) {
    List<String> json = new ArrayList<>(List.of("null"));
    if (original.isString()) {
      json.addAll(List.of("0", "true", "{}", "[" + original + "]"));
      json.add(IrContracts.TREES.writeValueAsString(original.stringValue() + "\n"));
    } else if (original.isBoolean()) {
      json.addAll(List.of("0", "\"" + original + "\"", "{}", "[" + original + "]"));
    } else if (original.isArray()) {
      json.addAll(List.of("0", "\"\"", "{}"));
    } else {
      json.addAll(List.of("0", "\"\"", "[]"));
    }
    return json.stream().map(IrContracts.TREES::readTree).toList();
  }

  // --- enum values --------------------------------------------------------------

  /** Every schema enum value is read, and nothing else; the goldens only show some of them. */
  @Test
  void everyEnumPositionAcceptsExactlyTheSchemaValues() {
    Set<JsonNode> visited = new HashSet<>();
    List<String> wrong = new ArrayList<>();
    mutationTargets()
        .forEach(target ->
            wrong.addAll(
                InlineEnums.violations(
                    target.schema(), target.json(), IrContracts.type(target.type()), visited)));
    assertThat(wrong).isEmpty();
    Set<JsonNode> declared = new HashSet<>();
    SCHEMA_FILES.forEach(file -> enumNodes(IrContracts.tree(file), declared));
    assertThat(visited).containsAll(declared);
  }

  private static void enumNodes(JsonNode node, Set<JsonNode> found) {
    if (node.path("enum").isArray()) {
      found.add(node.get("enum"));
    }
    node.values().forEach(child -> enumNodes(child, found));
  }

  // --- length limits and patterns (compact constructors) ------------------------

  /** The value is a pattern-valid prefix padded with 'a' up to maxLength, then one over. */
  @ParameterizedTest(name = "{0} {2} max {3}")
  @CsvSource(
      delimiter = ';',
      quoteCharacter = '`',
      value = {
        "Cause; {'reason':'stale','detailCode':'%s'}; a; 64",
        "Opaque; {'kind':'opaque','reason':'stale','sourcePointer':'%s'}; /; 256",
        "FactEntityId; {'kind':'exact','value':'%s'}; a/a/a/; 2048",
        "Coverage; {'kind':'complete','entityType':'user','tenant':'%s'}; a/; 512",
        "Federation; {'issuer':'%s','mfaBehavior':{'kind':'exact',"
            + "'value':'enforceMfaByFederatedIdp'}}; a; 512",
        "FactDeviceText; {'kind':'exact','value':'%s'}; a; 64",
        "ApproximationRef; {'kind':'entity','entityId':'a/a/a/a','reason':'stale',"
            + "'pointer':'%s'}; /; 256",
        "SnapshotRef; {'irVersion':'0.1','contentHash':'sha256:"
            + "0000000000000000000000000000000000000000000000000000000000000000',"
            + "'snapshotId':'%s'}; a; 128"
      })
  void maxLengthIsEnforced(String type, String template, String prefix, int max) {
    assertBoundary(type, template.replace('\'', '"'), prefix, "a", max);
  }

  @ParameterizedTest(name = "Provenance.{0} max {3}")
  @CsvSource({"connector, a, a, 32", "connectorVersion, 1.1., 1, 32", "operation, /, a, 256"})
  void provenanceMaxLengthIsEnforced(String property, String prefix, String padding, int max) {
    ObjectNode provenance =
        (ObjectNode)
            fragments().stream()
                .filter(f -> f.type().equals("Provenance"))
                .findFirst()
                .orElseThrow()
                .json()
                .deepCopy();
    provenance.put(property, "%s");
    assertBoundary("Provenance", provenance.toString(), prefix, padding, max);
  }

  @ParameterizedTest(name = "{0}.{1} max {3}")
  @CsvSource({"Domain, name, a, 253", "SignInBatch, tenant, a/, 512"})
  void memberMaxLengthIsEnforced(String type, String property, String prefix, int max) {
    ObjectNode copy =
        (ObjectNode)
            mutationTargets()
                .filter(d -> d.type().equals(type))
                .findFirst()
                .orElseThrow()
                .json()
                .deepCopy();
    copy.put(property, "%s");
    assertBoundary(type, copy.toString(), prefix, "a", max);
  }

  @Test
  void artifactRefMaxLengthIsEnforced() {
    ObjectNode fail = (ObjectNode) IrContracts.tree("golden/verdict-fail.json");
    fail.put("counterexampleRef", "%s");
    assertBoundary("Verdict", fail.toString(), "a", "a", 128);
  }

  /** Patterns and minLength beyond the trailing newline that every mutant tries. */
  @ParameterizedTest(name = "{0} {1} [{2}]")
  @CsvSource(
      delimiter = ';',
      quoteCharacter = '`',
      value = {
        "Federation; /issuer; ``",
        "Federation; /issuer; a b",
        "Federation; /issuer; idp-é",
        "FactDeviceText; /value; ``",
        "FactDeviceText; /value; Windöws",
        "Domain; /name; ``",
        "Domain; /name; user@contoso.example",
        "FactIp; /value; 1",
        "FactIp; /value; 198.51.100.7/32",
        "FactIp; /value; host.example",
        "FactCountry; /value; nz",
        "FactCountry; /value; NZL",
        "LocationDefinition; /cidrs/0; 192.0.2.0",
        "LocationDefinition; /cidrs/0; 192.0.2.0/1234",
        "ApproximationRef; /pointer; accountEnabled",
        "ApproximationRef; /pointer; /a~2",
        "Verdict; /proofRefs/0; ``",
        "Verdict; /proofRefs/0; proofs/0001",
        "SignInBatch; /from; 2026-01-15T10:00:00Z"
      })
  void aStringOutsideItsPatternIsRejected(String type, String pointer, String value) {
    // a golden value that has a string there (the approximated arm of a Fact has no value)
    JsonNode document =
        mutationTargets()
            .filter(d -> d.type().equals(type))
            .map(Document::json)
            .filter(json -> json.at(pointer).isString())
            .findFirst()
            .orElseThrow()
            .deepCopy();
    assertRoundTrip(type, document);
    int slash = pointer.lastIndexOf('/');
    apply(
        document,
        new Mutant(
            pointer.substring(0, slash), pointer.substring(slash + 1), StringNode.valueOf(value)));
    assertThat(IrContracts.rejects(IrContracts.bytes(document), IrContracts.type(type))).isTrue();
  }

  private static void assertBoundary(
      String type, String template, String prefix, String padding, int max) {
    String longest = prefix + padding.repeat(max - prefix.length());
    assertRoundTrip(type, IrContracts.TREES.readTree(template.formatted(longest)));
    assertThat(rejects(template.formatted(longest + padding), type)).isTrue();
  }
}
