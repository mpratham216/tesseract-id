package com.tesseractid.platform.credentials;

import static org.assertj.core.api.Assertions.assertThat;

import java.io.Serializable;
import java.lang.reflect.Modifier;
import java.util.Arrays;
import java.util.Map;
import org.junit.jupiter.api.Test;
import org.springframework.boot.context.properties.bind.Binder;
import org.springframework.boot.context.properties.source.MapConfigurationPropertySource;
import tools.jackson.core.JacksonException;
import tools.jackson.databind.json.JsonMapper;

/**
 * M1-S1a plan section 6, test 8. Looked up by name so the test source set compiles without them.
 */
class SecretPrintingTest {

  private static final String VALUE = "sentinel-S1a-not-a-secret-vault-token";

  private static Class<?> type(String name) throws ClassNotFoundException {
    return Class.forName("com.tesseractid.platform.credentials." + name);
  }

  private static String json(Object value) {
    try {
      return JsonMapper.builder().build().writeValueAsString(value);
    } catch (JacksonException refused) {
      return String.valueOf(refused.getMessage());
    }
  }

  @Test
  void neitherSecretNorVaultTokenShowsItsValue() throws Exception {
    Class<?> secretType = type("Secret");
    Class<?> tokenType = type("VaultToken");
    Object token =
        new Binder(new MapConfigurationPropertySource(Map.of("tesseract.vault.token", VALUE)))
            .bind("tesseract.vault", tokenType)
            .get();
    var field =
        Arrays.stream(tokenType.getDeclaredFields())
            .filter(f -> f.getType() == secretType)
            .findFirst()
            .orElseThrow(() -> new AssertionError("VaultToken holds no Secret"));
    field.setAccessible(true);
    Object secret = field.get(token);

    // control: the value really is in there
    var reveal = secretType.getDeclaredMethod("reveal");
    reveal.setAccessible(true);
    Object revealed = reveal.invoke(secret);
    assertThat(revealed instanceof char[] chars ? new String(chars) : revealed.toString())
        .isEqualTo(VALUE);

    for (Object holder : new Object[] {secret, token}) {
      assertThat(
              new String[] {
                holder.toString(),
                String.valueOf(holder),
                String.format("%s", holder),
                json(holder),
                json(Map.of("held", holder))
              })
          .allSatisfy(shown -> assertThat(shown).doesNotContain("S1a-not-a-secret"));
    }
    assertThat(Modifier.isFinal(secretType.getModifiers())).isTrue();
    assertThat(Serializable.class.isAssignableFrom(secretType)).isFalse();
    assertThat(tokenType.isRecord()).isFalse();
  }
}
