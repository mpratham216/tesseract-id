package spike.hand;

import com.fasterxml.jackson.annotation.*;
import com.fasterxml.jackson.databind.*;
import com.fasterxml.jackson.datatype.jsr310.JavaTimeModule;
import java.nio.file.*;
import java.time.OffsetDateTime;

/** Hand-written records for identity.json. Contract test = the golden round trip in main(). */
@JsonInclude(JsonInclude.Include.NON_NULL)
public record Identity(
    String id, OffsetDateTime observedAt, String nickname,
    @JsonInclude(JsonInclude.Include.ALWAYS) String managerId, // required + nullable: null must be written
    String middleName, String status, Approximated riskScore, Principal principal) {

  public record Approximated(double value, boolean approximated, String basis) {}

  @JsonTypeInfo(use = JsonTypeInfo.Id.NAME, property = "kind")
  @JsonSubTypes({@JsonSubTypes.Type(value = User.class, name = "user"),
                 @JsonSubTypes.Type(value = ServiceAccount.class, name = "service")})
  public sealed interface Principal permits User, ServiceAccount {}
  public record User(String email) implements Principal {}
  public record ServiceAccount(String ownerId) implements Principal {}

  public static void main(String[] a) throws Exception {
    var m = new ObjectMapper().registerModule(new JavaTimeModule())
        .configure(DeserializationFeature.FAIL_ON_UNKNOWN_PROPERTIES, true)
        .configure(SerializationFeature.WRITE_DATES_AS_TIMESTAMPS, false)
        .configure(DeserializationFeature.ADJUST_DATES_TO_CONTEXT_TIME_ZONE, false);
    var golden = m.readTree(Files.readString(Path.of(a[0])));
    var back = m.valueToTree(m.treeToValue(golden, Identity.class));
    System.out.println("ROUNDTRIP_EQUAL " + golden.equals(back));
    System.out.println(back);
  }
}
