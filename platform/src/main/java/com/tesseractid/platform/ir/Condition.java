package com.tesseractid.platform.ir;

import com.fasterxml.jackson.annotation.JsonSubTypes;
import com.fasterxml.jackson.annotation.JsonTypeInfo;
import com.fasterxml.jackson.annotation.JsonTypeName;
import java.util.List;

@JsonTypeInfo(use = JsonTypeInfo.Id.NAME, property = "kind")
@JsonSubTypes({
  @JsonSubTypes.Type(Condition.Users.class),
  @JsonSubTypes.Type(Condition.Applications.class),
  @JsonSubTypes.Type(Condition.Locations.class),
  @JsonSubTypes.Type(Condition.Platforms.class),
  @JsonSubTypes.Type(Condition.ClientApps.class),
  @JsonSubTypes.Type(Condition.Devices.class),
  @JsonSubTypes.Type(Condition.SignInRiskLevels.class),
  @JsonSubTypes.Type(Condition.UserRiskLevels.class),
  @JsonSubTypes.Type(Opaque.class)
})
public sealed interface Condition
    permits Condition.Users,
        Condition.Applications,
        Condition.Locations,
        Condition.Platforms,
        Condition.ClientApps,
        Condition.Devices,
        Condition.SignInRiskLevels,
        Condition.UserRiskLevels,
        Opaque {

  @JsonTypeName("users")
  record Users(List<UserMember> include, List<UserMember> exclude) implements Condition {
    public Users {
      include = Checks.list(include, "include");
      exclude = Checks.list(exclude, "exclude");
    }
  }

  @JsonTypeName("applications")
  record Applications(List<ApplicationMember> include, List<ApplicationMember> exclude)
      implements Condition {
    public Applications {
      include = Checks.list(include, "include");
      exclude = Checks.list(exclude, "exclude");
    }
  }

  @JsonTypeName("locations")
  record Locations(List<LocationMember> include, List<LocationMember> exclude)
      implements Condition {
    public Locations {
      include = Checks.list(include, "include");
      exclude = Checks.list(exclude, "exclude");
    }
  }

  @JsonTypeName("platforms")
  record Platforms(List<PlatformMember> include, List<PlatformMember> exclude)
      implements Condition {
    public Platforms {
      include = Checks.list(include, "include");
      exclude = Checks.list(exclude, "exclude");
    }
  }

  @JsonTypeName("clientApps")
  record ClientApps(List<ClientAppMember> include, List<ClientAppMember> exclude)
      implements Condition {
    public ClientApps {
      include = Checks.list(include, "include");
      exclude = Checks.list(exclude, "exclude");
    }
  }

  @JsonTypeName("devices")
  record Devices(List<Opaque> include, List<Opaque> exclude) implements Condition {
    public Devices {
      include = Checks.list(include, "include");
      exclude = Checks.list(exclude, "exclude");
    }
  }

  @JsonTypeName("signInRiskLevels")
  record SignInRiskLevels(List<RiskMember> include, List<RiskMember> exclude) implements Condition {
    public SignInRiskLevels {
      include = Checks.list(include, "include");
      exclude = Checks.list(exclude, "exclude");
    }
  }

  @JsonTypeName("userRiskLevels")
  record UserRiskLevels(List<RiskMember> include, List<RiskMember> exclude) implements Condition {
    public UserRiskLevels {
      include = Checks.list(include, "include");
      exclude = Checks.list(exclude, "exclude");
    }
  }
}
