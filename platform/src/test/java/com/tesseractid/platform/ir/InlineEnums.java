package com.tesseractid.platform.ir;

import com.tesseractid.platform.ir.IrContracts.Ref;
import java.util.ArrayList;
import java.util.List;
import java.util.Map;
import java.util.Set;
import java.util.function.BiConsumer;
import tools.jackson.databind.JsonNode;
import tools.jackson.databind.node.ArrayNode;
import tools.jackson.databind.node.ObjectNode;
import tools.jackson.databind.node.StringNode;

/**
 * An inline schema enum is a {@code String} component, which reflection cannot check. So at every
 * enum position of a valid document, each schema value must be read and any other refused.
 */
final class InlineEnums {

  private InlineEnums() {}

  /** {@code visited} collects the {@code enum} arrays that were exercised. */
  static List<String> violations(Ref schema, JsonNode json, Class<?> type, Set<JsonNode> visited) {
    List<String> wrong = new ArrayList<>();
    walk(
        schema,
        json,
        "",
        (pointer, values) -> {
          visited.add(values);
          for (JsonNode value : values) {
            if (rejected(json, pointer, value.stringValue(), type)) {
              wrong.add(type.getSimpleName() + pointer + " refuses " + value);
            }
          }
          if (!rejected(json, pointer, "notInTheSchema", type)) {
            wrong.add(type.getSimpleName() + pointer + " accepts a value outside " + values);
          }
        });
    return wrong;
  }

  private static boolean rejected(JsonNode json, String pointer, String value, Class<?> type) {
    JsonNode copy = json.deepCopy();
    int slash = pointer.lastIndexOf('/');
    JsonNode parent = copy.at(pointer.substring(0, slash));
    String member = pointer.substring(slash + 1);
    if (parent instanceof ArrayNode array) {
      array.set(Integer.parseInt(member), StringNode.valueOf(value));
    } else {
      ((ObjectNode) parent).put(member, value);
    }
    return IrContracts.rejects(IrContracts.bytes(copy), type);
  }

  /** Calls the visitor with the pointer and {@code enum} array of each enum string. */
  private static void walk(
      Ref schema, JsonNode value, String pointer, BiConsumer<String, JsonNode> visitor) {
    JsonNode node = schema.node();
    if (node.has("$ref")) {
      Ref target = IrContracts.resolve(node.get("$ref").stringValue(), schema.file());
      walk(target, value, pointer, visitor);
    } else if (node.has("enum")) {
      visitor.accept(pointer, node.get("enum"));
    } else if (node.has("oneOf")) {
      walk(IrRoundTripTest.arm(schema, value), value, pointer, visitor);
    } else if (value.isObject()) {
      for (Map.Entry<String, JsonNode> property : value.properties()) {
        String name = property.getKey();
        Ref child = new Ref(schema.file(), "", node.get("properties").get(name));
        walk(child, property.getValue(), pointer + "/" + name, visitor);
      }
    } else if (value.isArray()) {
      Ref items = new Ref(schema.file(), "", node.get("items"));
      for (int i = 0; i < value.size(); i++) {
        walk(items, value.get(i), pointer + "/" + i, visitor);
      }
    }
  }
}
