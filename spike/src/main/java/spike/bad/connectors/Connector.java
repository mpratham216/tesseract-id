package spike.bad.connectors; public class Connector { public String run() { return new spike.bad.credentials.CredentialBroker().get("k"); } }
