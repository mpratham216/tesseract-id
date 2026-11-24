package spike;

import static org.assertj.core.api.Assertions.assertThat;

import com.github.dockerjava.api.model.Capability;
import java.net.URI;
import java.util.Map;
import org.junit.jupiter.api.Test;
import org.springframework.http.MediaType;
import org.springframework.vault.authentication.TokenAuthentication;
import org.springframework.vault.client.VaultEndpoint;
import org.springframework.vault.core.VaultTemplate;
import org.springframework.vault.support.Versioned;
import org.springframework.web.client.RestClient;
import org.testcontainers.containers.GenericContainer;
import org.testcontainers.junit.jupiter.Container;
import org.testcontainers.junit.jupiter.Testcontainers;
import org.testcontainers.utility.DockerImageName;

@Testcontainers
class VaultTest {
  static final String TOKEN = "spike-dev-token"; // dev-mode throwaway, not a secret

  @Container
  static final GenericContainer<?> VAULT =
      new GenericContainer<>(
              DockerImageName.parse(
                  "hashicorp/vault:1.20.4@sha256:268bb80aa9c6d13d65fcfa05c0c268caca068952240a8087291a6ce0b66e3a10"))
          .withEnv("VAULT_DEV_ROOT_TOKEN_ID", TOKEN)
          .withEnv("VAULT_DEV_LISTEN_ADDRESS", "0.0.0.0:8200")
          .withExposedPorts(8200)
          .withCreateContainerCmdModifier(c -> c.getHostConfig().withCapAdd(Capability.IPC_LOCK));

  static String base() {
    return "http://" + VAULT.getHost() + ":" + VAULT.getMappedPort(8200);
  }

  @Test
  void springVaultKv2ReadWrite() {
    var t =
        new VaultTemplate(VaultEndpoint.from(URI.create(base())), new TokenAuthentication(TOKEN));
    var kv = t.opsForVersionedKeyValue("secret");
    kv.put("sv/demo", Map.of("clientSecret", "synthetic-sv-value"));
    Versioned<Map<String, Object>> got = kv.get("sv/demo");
    assertThat(got.getData()).containsEntry("clientSecret", "synthetic-sv-value");
    System.out.println("LEAK spring-vault Versioned.toString = " + got);
  }

  @Test
  void plainRestClientKv2ReadWrite() {
    var rc = RestClient.builder().baseUrl(base()).defaultHeader("X-Vault-Token", TOKEN).build();
    rc.post()
        .uri("/v1/secret/data/plain/demo")
        .contentType(MediaType.APPLICATION_JSON)
        .body(Map.of("data", Map.of("clientSecret", "synthetic-plain-value")))
        .retrieve()
        .toBodilessEntity();
    Map<?, ?> r = rc.get().uri("/v1/secret/data/plain/demo").retrieve().body(Map.class);
    Map<?, ?> data = (Map<?, ?>) ((Map<?, ?>) r.get("data")).get("data");
    assertThat(data.get("clientSecret")).isEqualTo("synthetic-plain-value");
  }
}
