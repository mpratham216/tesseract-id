package com.tesseractid.platform.ir;

import java.util.List;

/** Root state document. */
public record Snapshot(
    String irVersion,
    List<String> tenants,
    String startedAt,
    String finishedAt,
    List<Coverage> coverage,
    List<User> users,
    List<Group> groups,
    List<GroupMembership> groupMemberships,
    List<RoleAssignment> roleAssignments,
    List<CaPolicy> caPolicies,
    List<NamedLocation> namedLocations,
    List<AuthStrength> authStrengths,
    List<AuthMethodPolicy> authMethodPolicies,
    List<UserAuthMethods> userAuthMethods,
    List<Domain> domains,
    List<Device> devices) {

  public Snapshot {
    Checks.irVersion(irVersion);
    tenants = Checks.nonEmpty(tenants, "tenants");
    tenants.forEach(Checks::tenantId);
    Checks.timestamp(startedAt);
    Checks.timestamp(finishedAt);
    coverage = Checks.list(coverage, "coverage");
    users = Checks.list(users, "users");
    groups = Checks.list(groups, "groups");
    groupMemberships = Checks.list(groupMemberships, "groupMemberships");
    roleAssignments = Checks.list(roleAssignments, "roleAssignments");
    caPolicies = Checks.list(caPolicies, "caPolicies");
    namedLocations = Checks.list(namedLocations, "namedLocations");
    authStrengths = Checks.list(authStrengths, "authStrengths");
    authMethodPolicies = Checks.list(authMethodPolicies, "authMethodPolicies");
    userAuthMethods = Checks.list(userAuthMethods, "userAuthMethods");
    domains = Checks.list(domains, "domains");
    devices = Checks.list(devices, "devices");
  }
}
