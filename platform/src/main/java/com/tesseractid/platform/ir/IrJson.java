package com.tesseractid.platform.ir;

import com.fasterxml.jackson.annotation.JsonInclude;
import java.nio.ByteBuffer;
import java.nio.charset.CharacterCodingException;
import java.nio.charset.StandardCharsets;
import tools.jackson.core.JacksonException;
import tools.jackson.core.JsonParser;
import tools.jackson.core.JsonToken;
import tools.jackson.core.StreamReadFeature;
import tools.jackson.databind.BeanDescription;
import tools.jackson.databind.DeserializationConfig;
import tools.jackson.databind.DeserializationContext;
import tools.jackson.databind.DeserializationFeature;
import tools.jackson.databind.JavaType;
import tools.jackson.databind.JsonNode;
import tools.jackson.databind.MapperFeature;
import tools.jackson.databind.ValueDeserializer;
import tools.jackson.databind.cfg.CoercionAction;
import tools.jackson.databind.cfg.CoercionInputShape;
import tools.jackson.databind.deser.ValueDeserializerModifier;
import tools.jackson.databind.deser.std.StdScalarDeserializer;
import tools.jackson.databind.json.JsonMapper;
import tools.jackson.databind.module.SimpleModule;
import tools.jackson.databind.type.LogicalType;

/** The only reader and writer of IR documents: strict, from UTF-8 bytes. */
public final class IrJson {

  private static final long MAX_INTEGER = 1L << 53;

  // its own mapper, so no Boot property can loosen it (ADR-0006 rule 4)
  private static final JsonMapper MAPPER =
      JsonMapper.builder()
          .enable(StreamReadFeature.STRICT_DUPLICATE_DETECTION)
          .enable(DeserializationFeature.FAIL_ON_TRAILING_TOKENS)
          .enable(DeserializationFeature.FAIL_ON_UNKNOWN_PROPERTIES)
          .disable(MapperFeature.ALLOW_COERCION_OF_SCALARS)
          .withCoercionConfig(
              LogicalType.Textual,
              config ->
                  config
                      .setCoercion(CoercionInputShape.Integer, CoercionAction.Fail)
                      .setCoercion(CoercionInputShape.Boolean, CoercionAction.Fail))
          .changeDefaultPropertyInclusion(
              inclusion -> inclusion.withValueInclusion(JsonInclude.Include.NON_ABSENT))
          .addModule(new SimpleModule().setDeserializerModifier(new ExactEnums()))
          .build();

  private IrJson() {}

  public static <T> T read(byte[] json, Class<T> type) {
    requireUtf8(json);
    try {
      JsonNode tree = MAPPER.readTree(json);
      if (!tree.isObject()) {
        throw new IrException("root is not an object");
      }
      requireCanonicalTokens(tree);
      return MAPPER.treeToValue(tree, type);
    } catch (JacksonException e) {
      // no cause: Jackson messages quote the input
      throw new IrException("not a valid " + type.getSimpleName() + " document");
    }
  }

  public static byte[] write(Object value) {
    return MAPPER.writeValueAsBytes(value);
  }

  /** Jackson would auto-detect UTF-16/32 and accepts overlong UTF-8. */
  private static void requireUtf8(byte[] json) {
    // Jackson skips a leading BOM; Python refuses it (ADR-0006 rule 3)
    if (json.length >= 3
        && json[0] == (byte) 0xEF
        && json[1] == (byte) 0xBB
        && json[2] == (byte) 0xBF) {
      throw new IrException("byte order mark");
    }
    for (byte b : json) {
      if (b == 0) {
        throw new IrException("not UTF-8");
      }
    }
    try {
      StandardCharsets.UTF_8.newDecoder().decode(ByteBuffer.wrap(json));
    } catch (CharacterCodingException e) {
      throw new IrException("not UTF-8");
    }
  }

  /** No null, no float token, integers within 2^53; also where no record describes the content. */
  private static void requireCanonicalTokens(JsonNode node) {
    if (node.isNull() || node.isFloatingPointNumber()) {
      throw new IrException("null or non-integer number");
    }
    if (node.isIntegralNumber()
        && (!node.canConvertToLong()
            || node.longValue() > MAX_INTEGER
            || node.longValue() < -MAX_INTEGER)) {
      throw new IrException("integer out of range");
    }
    node.values().forEach(IrJson::requireCanonicalTokens);
  }

  /** Jackson's own enum reader trims, so it would accept {@code "stale "}. */
  private static final class ExactEnums extends ValueDeserializerModifier {
    @Override
    public ValueDeserializer<?> modifyEnumDeserializer(
        DeserializationConfig config,
        JavaType type,
        BeanDescription.Supplier description,
        ValueDeserializer<?> standard) {
      return new StdScalarDeserializer<Object>(type) {
        @Override
        public Object deserialize(JsonParser parser, DeserializationContext context) {
          if (parser.hasToken(JsonToken.VALUE_STRING)) {
            for (Object constant : type.getRawClass().getEnumConstants()) {
              if (((Enum<?>) constant).name().equals(parser.getString())) {
                return constant;
              }
            }
          }
          throw new IrException("not a " + type.getRawClass().getSimpleName() + " value");
        }
      };
    }
  }
}
