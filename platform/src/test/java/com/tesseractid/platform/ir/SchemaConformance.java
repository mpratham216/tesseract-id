package com.tesseractid.platform.ir;

import com.tesseractid.platform.ir.IrContracts.Ref;
import java.lang.reflect.ParameterizedType;
import java.lang.reflect.RecordComponent;
import java.lang.reflect.Type;
import java.util.ArrayList;
import java.util.Arrays;
import java.util.HashSet;
import java.util.LinkedHashMap;
import java.util.List;
import java.util.Map;
import java.util.Optional;
import java.util.Set;
import java.util.function.Function;
import java.util.stream.Collectors;
import tools.jackson.databind.JsonNode;

/**
 * ADR-0006 rule 5: compares Java types with schema nodes. Mapping rules:
 *
 * <ul>
 *   <li>object {@code $def} X: record X; components are the properties, minus inline {@code const}
 *       ones (the discriminator)
 *   <li>string {@code $def} without enum: {@code String}; with enum: enum X, compared by wire value
 *   <li>union {@code $def} X: sealed interface X permitting exactly one record per arm: type Y for
 *       a {@code $ref} to Y, nested {@code X.<Tag>} for an inline arm ({@code Fidelity.Exact})
 *   <li>optional property: {@code Optional<T>}; required: not Optional
 *   <li>inline object property p of {@code $def} X: nested record {@code X.<P>} ({@code
 *       SignIn.Context})
 *   <li>boolean: {@code boolean} or {@code Boolean}; integer: {@code long} or {@code Long}; array:
 *       {@code List<element>}
 * </ul>
 */
final class SchemaConformance {

  private final Function<String, Class<?>> named;
  private final Function<Object, String> wire;
  private final Set<String> seen = new HashSet<>();
  final List<String> differences = new ArrayList<>();

  SchemaConformance(Function<String, Class<?>> named, Function<Object, String> wire) {
    this.named = named;
    this.wire = wire;
  }

  /** True when this $def has a Java type of its own. */
  static boolean isNamed(JsonNode def) {
    return def.has("oneOf") || def.has("enum") || def.path("type").asString("").equals("object");
  }

  /** A $def (or root document) against the type that stands for it. */
  void checkDef(Ref def, Class<?> type) {
    if (!seen.add(def.file() + "#" + def.name() + " " + type.getName())) {
      return;
    }
    if (def.node().has("enum")) {
      checkEnum(def, type);
    } else if (def.node().has("oneOf")) {
      checkUnion(def, type);
    } else {
      checkRecord(def, type);
    }
  }

  private void checkEnum(Ref def, Class<?> type) {
    if (!type.isEnum()) {
      differences.add(type.getSimpleName() + ": not an enum");
      return;
    }
    Set<String> expected =
        def.node().get("enum").valueStream().map(JsonNode::stringValue).collect(Collectors.toSet());
    Set<String> actual =
        Arrays.stream(type.getEnumConstants()).map(wire).collect(Collectors.toSet());
    if (!expected.equals(actual)) {
      differences.add(type.getSimpleName() + ": constants " + actual + ", schema " + expected);
    }
  }

  private void checkUnion(Ref union, Class<?> type) {
    if (!type.isInterface() || !type.isSealed()) {
      differences.add(type.getSimpleName() + ": not a sealed interface");
      return;
    }
    Map<Class<?>, Ref> arms = new LinkedHashMap<>();
    for (JsonNode branch : union.node().get("oneOf")) {
      if (branch.has("$ref")) {
        Ref target = IrContracts.resolve(branch.get("$ref").stringValue(), union.file());
        arms.put(named.apply(target.name()), target);
      } else {
        String tag = discriminator(branch);
        String nested = capitalised(tag);
        arms.put(named.apply(union.name() + "$" + nested), new Ref(union.file(), nested, branch));
      }
    }
    Set<Class<?>> permitted = Set.of(type.getPermittedSubclasses());
    if (!permitted.equals(arms.keySet())) {
      differences.add(
          type.getSimpleName() + ": arms " + names(permitted) + ", schema " + names(arms.keySet()));
    }
    arms.forEach((arm, ref) -> checkDef(ref, arm));
  }

  private static String capitalised(String name) {
    return Character.toUpperCase(name.charAt(0)) + name.substring(1);
  }

  private static String discriminator(JsonNode branch) {
    for (Map.Entry<String, JsonNode> property : branch.get("properties").properties()) {
      if (property.getValue().has("const")) {
        return property.getValue().get("const").stringValue();
      }
    }
    throw new AssertionError("union arm without a const: " + branch);
  }

  private static Set<String> names(Set<Class<?>> types) {
    return types.stream().map(Class::getSimpleName).collect(Collectors.toSet());
  }

  private void checkRecord(Ref def, Class<?> type) {
    JsonNode schema = def.node();
    if (!type.isRecord()) {
      differences.add(type.getSimpleName() + ": not a record");
      return;
    }
    Map<String, JsonNode> properties = new LinkedHashMap<>();
    for (Map.Entry<String, JsonNode> property : schema.get("properties").properties()) {
      if (!property.getValue().has("const")) {
        properties.put(property.getKey(), property.getValue());
      }
    }
    Map<String, Type> components = new LinkedHashMap<>();
    for (RecordComponent component : type.getRecordComponents()) {
      components.put(component.getName(), component.getGenericType());
    }
    if (!properties.keySet().equals(components.keySet())) {
      differences.add(
          type.getSimpleName()
              + ": components "
              + components.keySet()
              + ", schema "
              + properties.keySet());
    }
    Set<String> required =
        schema
            .path("required")
            .valueStream()
            .map(JsonNode::stringValue)
            .collect(Collectors.toSet());
    components.forEach((name, javaType) -> {
      if (!properties.containsKey(name)) {
        return;
      }
      String where = type.getSimpleName() + "." + name;
      Type element = argument(javaType, Optional.class);
      if ((element == null) != required.contains(name)) {
        differences.add(
            where + (element == null ? ": optional, not Optional" : ": required, is Optional"));
      }
      Type actual = element == null ? javaType : element;
      JsonNode property = properties.get(name);
      if (property.path("type").asString("").equals("object")) {
        String nested = def.name() + "$" + capitalised(name);
        Class<?> expected = named.apply(nested);
        expect(actual == expected, where, nested.replace('$', '.'), actual);
        checkDef(new Ref(def.file(), nested, property), expected);
      } else {
        checkType(def.file(), property, actual, where);
      }
    });
  }

  private static Type argument(Type type, Class<?> raw) {
    return type instanceof ParameterizedType p && p.getRawType() == raw
        ? p.getActualTypeArguments()[0]
        : null;
  }

  private void checkType(String file, JsonNode schema, Type actual, String where) {
    if (schema.has("$ref")) {
      Ref target = IrContracts.resolve(schema.get("$ref").stringValue(), file);
      if (isNamed(target.node())) {
        Class<?> type = named.apply(target.name());
        expect(actual == type, where, type.getSimpleName(), actual);
        checkDef(target, type);
      } else {
        checkType(target.file(), target.node(), actual, where);
      }
      return;
    }
    switch (schema.path("type").asString("")) {
      case "string" -> expect(actual == String.class, where, "String", actual);
      case "boolean" ->
          expect(actual == boolean.class || actual == Boolean.class, where, "Boolean", actual);
      case "integer" -> expect(actual == long.class || actual == Long.class, where, "Long", actual);
      case "array" -> {
        Type element = argument(actual, List.class);
        expect(element != null, where, "List<element>", actual);
        if (element != null) {
          checkType(file, schema.get("items"), element, where + "[]");
        }
      }
      default -> differences.add(where + ": unsupported inline schema " + schema);
    }
  }

  private void expect(boolean ok, String where, String expected, Type actual) {
    if (!ok) {
      differences.add(where + ": expected " + expected + ", is " + actual.getTypeName());
    }
  }
}
