package com.tesseractid.platform.ir;

import java.util.List;
import tools.jackson.databind.JsonNode;

/** Root state document. The {@code JsonNode} arrays get their records in C1-S4b and C1-S5. */
public record Snapshot(
    String irVersion,
    List<String> tenants,
    String startedAt,
    String finishedAt,
    List<Coverage> coverage,
    List<JsonNode> users,
    List<JsonNode> groups,
    List<JsonNode> groupMemberships,
    List<JsonNode> roleAssignments,
    List<JsonNode> caPolicies,
    List<JsonNode> namedLocations,
    List<JsonNode> authStrengths,
    List<JsonNode> authMethodPolicies,
    List<JsonNode> userAuthMethods,
    List<JsonNode> domains,
    List<JsonNode> devices) {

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
