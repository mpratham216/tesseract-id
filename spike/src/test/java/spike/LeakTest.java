package spike;

import static org.assertj.core.api.Assertions.assertThat;

import org.junit.jupiter.api.Test;
import tools.jackson.databind.json.JsonMapper;

class LeakTest {
  record Plain(String user, String secret) {}

  /** Holder: no value in toString; reveal() is the only way out. */
  static final class Secret {
    private final char[] v;

    Secret(String s) {
      v = s.toCharArray();
    }

    String reveal() {
      return new String(v);
    }

    @Override
    public String toString() {
      return "Secret[REDACTED]";
    }
  }

  record Safe(String user, Secret secret) {}

  static final String V = "synthetic-value-123";

  @Test
  void defaultsLeak() {
    var p = new Plain("svc", V);
    assertThat(p.toString()).contains(V);
    assertThat(String.format("%s", p)).contains(V);
    assertThat(new IllegalStateException("bad " + p).getMessage()).contains(V);
    System.out.println("LEAK default record toString = " + p);
  }

  @Test
  void secretHolderDoesNotLeak() {
    var s = new Safe("svc", new Secret(V));
    assertThat(s.toString()).doesNotContain(V);
    assertThat(String.format("%s %s", s, s.secret())).doesNotContain(V);
    assertThat(new IllegalStateException("bad " + s).getMessage()).doesNotContain(V);
    String json = JsonMapper.builder().build().writeValueAsString(s);
    System.out.println("JACKSON json of Safe = " + json);
    assertThat(s.secret().reveal()).isEqualTo(V);
  }
}
