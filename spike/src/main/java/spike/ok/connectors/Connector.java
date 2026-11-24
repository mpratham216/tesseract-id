package spike.ok.connectors; public class Connector { public String run() { return new spike.ok.credentials.CredentialBroker().get("k"); } }
