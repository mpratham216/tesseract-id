package com.tesseractid.platform.ir;

import static org.assertj.core.api.Assertions.fail;

import java.io.IOException;
import java.io.UncheckedIOException;
import java.lang.reflect.InvocationTargetException;
import java.nio.file.Files;
import java.nio.file.Path;
import java.util.ArrayList;
import java.util.List;
import java.util.Map;
import java.util.Set;
import tools.jackson.databind.JsonNode;
import tools.jackson.databind.json.JsonMapper;

/**
 * The schemas and goldens in {@code ../contracts}, and the production IR API, reached by name so
 * the tests compile before it exists.
 */
final class IrContracts {

  private IrContracts() {}

  static final String PACKAGE = "com.tesseractid.platform.ir";
  static final Path ROOT = Path.of("..", "contracts", "ir", "v0");

  /**
   * Schema files whose records arrive later: their arrays on Snapshot are {@code List<JsonNode>}
   * until then. QA removes {@code directory.json} in C1-S4b and the rest in C1-S5.
   */
  static final Set<String> PENDING =
      Set.of("directory.json", "policy.json", "auth.json", "domain.json", "device.json");

  /** A test-side reader only; the production reader is {@code IrJson}. */
  static final JsonMapper TREES = JsonMapper.builder().build();

  static byte[] bytes(String path) {
    try {
      return Files.readAllBytes(ROOT.resolve(path));
    } catch (IOException e) {
      throw new UncheckedIOException(e);
    }
  }

  static JsonNode tree(String path) {
    return TREES.readTree(bytes(path));
  }

  static byte[] bytes(JsonNode node) {
    return TREES.writeValueAsBytes(node);
  }

  /** A schema node: the file it is in, its $def name if reached by one, and the node. */
  record Ref(String file, String name, JsonNode node) {}

  static Ref resolve(String ref, String currentFile) {
    int hash = ref.indexOf('#');
    String file = hash == 0 ? currentFile : ref.substring(0, hash < 0 ? ref.length() : hash);
    String pointer = hash < 0 ? "" : ref.substring(hash + 1);
    JsonNode node = tree(file).at(pointer);
    return new Ref(file, pointer.substring(pointer.lastIndexOf('/') + 1), node);
  }

  static Set<String> pendingArrays() {
    List<String> names = new ArrayList<>();
    for (Map.Entry<String, JsonNode> property :
        tree("snapshot.json").get("properties").properties()) {
      JsonNode ref = property.getValue().path("items").path("$ref");
      if (ref.isString() && PENDING.contains(ref.stringValue().split("#")[0])) {
        names.add(property.getKey());
      }
    }
    return Set.copyOf(names);
  }

  // --- the production API, by name ------------------------------------------

  static Class<?> type(String name) {
    try {
      return Class.forName(PACKAGE + "." + name);
    } catch (ClassNotFoundException e) {
      return fail("missing type " + PACKAGE + "." + name);
    }
  }

  /** {@code public static <T> T IrJson.read(byte[] json, Class<T> type)} */
  static Object read(byte[] json, Class<?> type) {
    return invoke("read", new Class<?>[] {byte[].class, Class.class}, json, type);
  }

  /** {@code public static byte[] IrJson.write(Object value)} */
  static byte[] write(Object value) {
    return (byte[]) invoke("write", new Class<?>[] {Object.class}, value);
  }

  private static Object invoke(String method, Class<?>[] parameters, Object... arguments) {
    try {
      return type("IrJson").getMethod(method, parameters).invoke(null, arguments);
    } catch (InvocationTargetException e) {
      if (e.getCause() instanceof RuntimeException thrown) {
        throw thrown;
      }
      throw new AssertionError(e.getCause());
    } catch (ReflectiveOperationException e) {
      throw new AssertionError("missing public static IrJson." + method, e);
    }
  }

  /** True when the reader refuses with its typed error; any other exception fails the test. */
  static boolean rejects(byte[] json, Class<?> type) {
    Class<?> typed = type("IrException");
    type("IrJson");
    try {
      read(json, type);
      return false;
    } catch (RuntimeException e) {
      if (!typed.isInstance(e)) {
        throw new AssertionError("expected IrException, got " + e, e);
      }
      return true;
    }
  }
}
