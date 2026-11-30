package com.tesseractid.platform.ir;

/** {@code observed} is the vendor's answer, kept apart so an evaluator reads only the context. */
public record SignIn(
    String id,
    Provenance provenance,
    Fidelity fidelity,
    String occurredAt,
    String userId,
    Context context,
    Observed observed) {

  public SignIn {
    Checks.entityId(id);
    Checks.required(provenance, "provenance");
    Checks.required(fidelity, "fidelity");
    Checks.timestamp(occurredAt);
    Checks.entityId(userId);
    Checks.required(context, "context");
    Checks.required(observed, "observed");
  }

  public record Context(
      FactEntityId appId,
      FactClientApp clientApp,
      FactIp ip,
      FactCountry country,
      FactSignInDevice device,
      FactRiskLevel signInRisk,
      FactRiskLevel userRisk,
      FactMethods methodsUsed) {
    public Context {
      Checks.required(appId, "appId");
      Checks.required(clientApp, "clientApp");
      Checks.required(ip, "ip");
      Checks.required(country, "country");
      Checks.required(device, "device");
      Checks.required(signInRisk, "signInRisk");
      Checks.required(userRisk, "userRisk");
      Checks.required(methodsUsed, "methodsUsed");
    }
  }

  public record Observed(FactSignInResult result, FactPolicyResults policyResults) {
    public Observed {
      Checks.required(result, "result");
      Checks.required(policyResults, "policyResults");
    }
  }
}
