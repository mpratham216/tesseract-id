import com.fasterxml.jackson.databind.*;
import com.fasterxml.jackson.datatype.jsr310.JavaTimeModule;
import java.nio.file.*;

public class J2pRt {
  public static void main(String[] a) throws Exception {
    var m = new ObjectMapper().registerModule(new JavaTimeModule())
        .configure(SerializationFeature.WRITE_DATES_AS_TIMESTAMPS, false)
        .configure(DeserializationFeature.ADJUST_DATES_TO_CONTEXT_TIME_ZONE, false);
    var golden = m.readTree(Files.readString(Path.of(a[0])));
    var back = m.valueToTree(m.treeToValue(golden, spike.j2p.Identity.class));
    System.out.println("ROUNDTRIP_EQUAL " + golden.equals(back));
    System.out.println(back);
    try { m.readValue("{\"bogus\":1}", spike.j2p.Identity.class); System.out.println("extra-prop ACCEPTED"); } catch (Exception e) { System.out.println("extra-prop rejected"); }
  }
}
