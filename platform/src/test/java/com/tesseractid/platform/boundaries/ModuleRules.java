package com.tesseractid.platform.boundaries;

import static com.tngtech.archunit.core.domain.JavaClass.Predicates.resideInAPackage;
import static com.tngtech.archunit.lang.syntax.ArchRuleDefinition.classes;
import static com.tngtech.archunit.lang.syntax.ArchRuleDefinition.noClasses;

import com.tngtech.archunit.base.DescribedPredicate;
import com.tngtech.archunit.core.domain.JavaAccess;
import com.tngtech.archunit.core.domain.JavaClass;
import com.tngtech.archunit.lang.ArchCondition;
import com.tngtech.archunit.lang.ArchRule;
import com.tngtech.archunit.lang.ConditionEvents;
import com.tngtech.archunit.lang.SimpleConditionEvent;
import java.io.IOException;
import java.io.UncheckedIOException;
import java.lang.reflect.Constructor;
import java.lang.reflect.Executable;
import java.lang.reflect.Field;
import java.lang.reflect.GenericArrayType;
import java.lang.reflect.Method;
import java.lang.reflect.Modifier;
import java.lang.reflect.ParameterizedType;
import java.lang.reflect.Type;
import java.lang.reflect.WildcardType;
import java.net.URI;
import java.nio.charset.StandardCharsets;
import java.nio.file.Files;
import java.nio.file.Path;
import java.time.Duration;
import java.util.ArrayList;
import java.util.List;
import java.util.Set;
import java.util.function.Predicate;
import java.util.regex.Matcher;
import java.util.regex.Pattern;
import java.util.stream.Stream;
import org.springframework.boot.context.properties.ConfigurationProperties;

/**
 * The C2 plan's module boundary rules, parameterised by the root package, so that the same rule
 * runs against production code and against fixtures that must break it. Limit: a lambda that
 * implements an interface is not a class in bytecode, so the "implements" rules cannot see it.
 */
final class ModuleRules {

  private ModuleRules() {}

  // --- rule 2 ---------------------------------------------------------------

  static ArchRule onlyWormholeDependsOnCredentials(String root) {
    return classes()
        .that()
        .resideInAPackage(root + ".credentials..")
        .should()
        .onlyHaveDependentClassesThat()
        .resideInAnyPackage(root + ".credentials..", root + ".wormhole..")
        .allowEmptyShould(true);
  }

  static ArchRule onlyWormholeAndCredentialsDependOnEgress(String root) {
    return classes()
        .that()
        .resideInAPackage(root + ".egress..")
        .should()
        .onlyHaveDependentClassesThat()
        .resideInAnyPackage(root + ".egress..", root + ".wormhole..", root + ".credentials..")
        .allowEmptyShould(true);
  }

  /** Calls and method references alike. */
  static ArchRule onlyCredentialsUsesTokenEndpointAndVault(String root) {
    return noClasses()
        .that()
        .resideOutsideOfPackages(root + ".credentials..", root + ".egress..")
        .should(
            access(
                "use EgressClients.tokenEndpoint, vault or vaultWrite",
                a ->
                    a.getTargetOwner().getName().equals(root + ".egress.EgressClients")
                        && Set.of("tokenEndpoint", "vault", "vaultWrite")
                            .contains(a.getTarget().getName())))
        .allowEmptyShould(true);
  }

  // --- rule 3 ---------------------------------------------------------------

  private static final Pattern CLIENT_TYPES =
      Pattern.compile(
          "java\\.net\\.http\\..*"
              + "|java\\.net\\.(Socket|ServerSocket|DatagramSocket|MulticastSocket)"
              + "|java\\.net\\.(HttpURLConnection|URLConnection)"
              + "|javax\\.net\\.(ssl\\.)?(SSL)?(Server)?Socket(Factory)?"
              + "|javax\\.net\\.ssl\\.HttpsURLConnection"
              + "|java\\.nio\\.channels\\.(Asynchronous)?(Server)?SocketChannel"
              + "|java\\.nio\\.channels\\.DatagramChannel"
              + "|org\\.springframework\\.web\\.client\\.(RestClient|RestTemplate)(\\$.*)?"
              + "|org\\.springframework\\.web\\.reactive\\.function\\.client\\.WebClient(\\$.*)?");

  static ArchRule onlyEgressUsesHttpAndSocketTypes(String root) {
    DescribedPredicate<JavaClass> clientType =
        new DescribedPredicate<>("an HTTP or socket client type") {
          @Override
          public boolean test(JavaClass type) {
            return CLIENT_TYPES.matcher(type.getName()).matches()
                || type.isAssignableTo("org.springframework.http.client.ClientHttpRequestFactory");
          }
        };
    // ADR-0010 point 8: one class outside egress, and only that class, may hold a client type
    return noClasses()
        .that()
        .resideOutsideOfPackage(root + ".egress..")
        .and()
        .doNotHaveFullyQualifiedName(root + ".verification.HttpEngineClient")
        .should()
        .dependOnClassesThat(clientType)
        .orShould(
            access(
                "open a connection from a URL",
                a ->
                    a.getTargetOwner().getName().equals("java.net.URL")
                        && Set.of("openConnection", "openStream", "getContent")
                            .contains(a.getTarget().getName())))
        .allowEmptyShould(true);
  }

  static ArchRule onlyEgressCallsIntercept(String root) {
    return noClasses()
        .that()
        .resideOutsideOfPackage(root + ".egress..")
        .should(
            access(
                "call intercept",
                a ->
                    a.getTarget().getName().equals("intercept")
                        && a.getTargetOwner()
                            .isAssignableTo(
                                "org.springframework.http.client.ClientHttpRequestInterceptor")))
        .allowEmptyShould(true);
  }

  static ArchRule onlyEgressImplementsRequestExecution(String root) {
    return noClasses()
        .that()
        .resideOutsideOfPackage(root + ".egress..")
        .should()
        .beAssignableTo("org.springframework.http.client.ClientHttpRequestExecution")
        .allowEmptyShould(true);
  }

  static ArchRule onlyCredentialsImplementsVendorAuthorizer(String root) {
    return noClasses()
        .that(DescribedPredicate.not(resideInAPackage(root + ".credentials..")))
        .should()
        .beAssignableTo(root + ".credentials.VendorAuthorizer")
        .allowEmptyShould(true);
  }

  /** Public API: public top-level types of the module's base package. */
  static ArchRule egressPublicApiExposesNoClientType(String root) {
    return classes()
        .that()
        .resideInAPackage(root + ".egress")
        .and()
        .arePublic()
        .should(
            new ArchCondition<JavaClass>("expose no Spring or JDK client type") {
              @Override
              public void check(JavaClass type, ConditionEvents events) {
                for (String exposed : exposedClientTypes(type.reflect())) {
                  events.add(SimpleConditionEvent.violated(type, type.getName() + " " + exposed));
                }
              }
            })
        .allowEmptyShould(true);
  }

  private static final Pattern EXPOSED =
      Pattern.compile(
          "java\\.net\\.http\\..*|java\\.net\\.(HttpURLConnection|URLConnection|Socket)"
              + "|org\\.springframework\\.(http|web)\\..*");

  private static final String AUTHORIZER =
      "org.springframework.http.client.ClientHttpRequestInterceptor";

  private static List<String> exposedClientTypes(Class<?> type) {
    List<String> found = new ArrayList<>();
    if (type.getGenericSuperclass() != null) {
      collect(type.getGenericSuperclass(), "as superclass", found);
    }
    for (Type parent : type.getGenericInterfaces()) {
      collect(parent, "as interface", found);
    }
    for (Field field : type.getDeclaredFields()) {
      if (isApi(field.getModifiers())) {
        collect(field.getGenericType(), "in field " + field.getName(), found);
      }
    }
    for (Method method : type.getDeclaredMethods()) {
      if (isApi(method.getModifiers()) && !method.isSynthetic()) {
        collect(method.getGenericReturnType(), "returned by " + method.getName(), found);
        parameters(method, found);
      }
    }
    for (Constructor<?> constructor : type.getDeclaredConstructors()) {
      if (isApi(constructor.getModifiers())) {
        parameters(constructor, found);
      }
    }
    // public nested types, such as the client handles, are API too
    for (Class<?> nested : type.getDeclaredClasses()) {
      if (isApi(nested.getModifiers())) {
        found.addAll(exposedClientTypes(nested));
      }
    }
    return found;
  }

  private static boolean isApi(int modifiers) {
    return Modifier.isPublic(modifiers) || Modifier.isProtected(modifiers);
  }

  private static void parameters(Executable executable, List<String> found) {
    for (Type parameter : executable.getGenericParameterTypes()) {
      if (!parameter.getTypeName().equals(AUTHORIZER)) {
        collect(parameter, "taken by " + executable.getName(), found);
      }
    }
    for (Type thrown : executable.getGenericExceptionTypes()) {
      collect(thrown, "thrown by " + executable.getName(), found);
    }
  }

  private static void collect(Type type, String where, List<String> found) {
    switch (type) {
      case Class<?> c when c.isArray() -> collect(c.getComponentType(), where, found);
      case Class<?> c -> {
        if (EXPOSED.matcher(c.getName()).matches()) {
          found.add("exposes " + c.getName() + " " + where);
        }
      }
      case ParameterizedType p -> {
        collect(p.getRawType(), where, found);
        for (Type argument : p.getActualTypeArguments()) {
          collect(argument, where, found);
        }
      }
      case GenericArrayType a -> collect(a.getGenericComponentType(), where, found);
      case WildcardType w -> {
        for (Type bound : w.getUpperBounds()) {
          collect(bound, where, found);
        }
        for (Type bound : w.getLowerBounds()) {
          collect(bound, where, found);
        }
      }
      default -> {
        // a type variable
      }
    }
  }

  /** Satisfied by every matching call or method reference; used with {@code noClasses()}. */
  private static ArchCondition<JavaClass> access(
      String description, Predicate<JavaAccess<?>> matching) {
    return new ArchCondition<>(description) {
      @Override
      public void check(JavaClass type, ConditionEvents events) {
        Stream.concat(
                type.getAccessesFromSelf().stream(), type.getCodeUnitReferencesFromSelf().stream())
            .filter(matching)
            .forEach(a -> events.add(SimpleConditionEvent.satisfied(type, a.getDescription())));
      }
    };
  }

  // --- ADR-0008: egress keeps nothing between exchanges ----------------------

  /** Per-exchange types, each named here: their own fields are exempt, and nobody may keep one. */
  static final Set<String> PER_EXCHANGE =
      Set.of("EgressResponse", "EgressException", "Exchange", "CappedBody");

  private static final Set<String> KEEPABLE =
      Set.of(
          URI.class.getName(),
          Duration.class.getName(),
          "org.slf4j.Logger",
          "java.net.http.HttpClient",
          "org.springframework.web.client.RestClient",
          "org.springframework.http.client.JdkClientHttpRequestFactory",
          AUTHORIZER);

  /** Violations of the field allow-list in one egress class. */
  static List<String> keptState(String root, Class<?> type) {
    List<String> violations = new ArrayList<>();
    if (PER_EXCHANGE.contains(type.getSimpleName()) || isConfigurationRecord(type)) {
      return violations;
    }
    for (Field field : type.getDeclaredFields()) {
      if (field.isSynthetic()) {
        continue;
      }
      Class<?> kept = field.getType();
      boolean isFinal = Modifier.isFinal(field.getModifiers());
      boolean constant = Modifier.isStatic(field.getModifiers()) && kept == String.class;
      boolean ownType =
          kept.getName().startsWith(root + ".egress.")
              && !PER_EXCHANGE.contains(kept.getSimpleName());
      boolean allowed =
          constant
              || kept.isPrimitive()
              || kept.isEnum()
              || KEEPABLE.contains(kept.getName())
              || ownType;
      if (!isFinal || !allowed) {
        violations.add(type.getName() + "." + field.getName() + " : " + kept.getName());
      }
    }
    return violations;
  }

  private static boolean isConfigurationRecord(Class<?> type) {
    return type.isRecord() && type.isAnnotationPresent(ConfigurationProperties.class);
  }

  // --- rules 4 and 5: source scans -------------------------------------------

  private static final Pattern VAULT_TOKEN_SETTING = Pattern.compile("(?i)(?<!x-)vault[._-]token");
  private static final Pattern VAULT_ADDRESS_SETTING = Pattern.compile("(?i)vault[._-]addr");
  private static final Pattern VAULT_PREFIX = Pattern.compile("tesseract\\.vault(?![.\\w])");

  /** Rule 4. {@code main} is a {@code src/main} directory. */
  static List<String> vaultSettingViolations(Path main) {
    List<String> violations = new ArrayList<>();
    for (Path file : sources(main)) {
      if (file.getFileName().toString().equals("application.yml")) {
        continue;
      }
      String module = moduleOf(file);
      String text = read(file);
      if (VAULT_TOKEN_SETTING.matcher(text).find() && !module.equals("credentials")) {
        violations.add(file.getFileName() + ": Vault token setting outside credentials");
      }
      if (VAULT_ADDRESS_SETTING.matcher(text).find() && !module.equals("egress")) {
        violations.add(file.getFileName() + ": Vault address setting outside egress");
      }
      if (VAULT_PREFIX.matcher(text).find()
          && !module.equals("egress")
          && !module.equals("credentials")) {
        violations.add(file.getFileName() + ": Vault settings prefix in another module");
      }
    }
    return violations;
  }

  private static final Pattern JAVA_STRING =
      Pattern.compile("\"\"\"([\\s\\S]*?)\"\"\"|\"((?:\\\\.|[^\"\\\\\\n])*)\"");
  private static final Pattern QUALIFIED_TABLE =
      Pattern.compile(
          "(?i)\\b(?:from|join|into|update|table|truncate|references)\\s+\"?(audit|snapshots)\"?\\.");

  /** Rule 5: SQL in a module's string literals names only the module's own schema. */
  static List<String> foreignSchemaViolations(Path main) {
    List<String> violations = new ArrayList<>();
    for (Path file : sources(main)) {
      if (!file.toString().endsWith(".java")) {
        continue;
      }
      StringBuilder literals = new StringBuilder();
      Matcher string = JAVA_STRING.matcher(read(file));
      while (string.find()) {
        literals.append(string.group(1) != null ? string.group(1) : string.group(2)).append(' ');
      }
      Matcher table = QUALIFIED_TABLE.matcher(literals.toString().replaceAll("\\s+", " "));
      while (table.find()) {
        if (!table.group(1).equalsIgnoreCase(moduleOf(file))) {
          violations.add(file.getFileName() + ": names schema " + table.group(1));
        }
      }
    }
    return violations;
  }

  private static List<Path> sources(Path main) {
    try (Stream<Path> files = Files.walk(main)) {
      return files
          .filter(Files::isRegularFile)
          .filter(f -> f.toString().matches(".*\\.(java|ya?ml|properties|xml)"))
          .toList();
    } catch (IOException e) {
      throw new UncheckedIOException(e);
    }
  }

  private static String moduleOf(Path file) {
    String path = file.toString().replace('\\', '/');
    Matcher module = Pattern.compile("com/tesseractid/platform/([^/]+)/").matcher(path);
    return module.find() ? module.group(1) : "";
  }

  private static String read(Path file) {
    try {
      return Files.readString(file, StandardCharsets.UTF_8);
    } catch (IOException e) {
      throw new UncheckedIOException(e);
    }
  }
}
