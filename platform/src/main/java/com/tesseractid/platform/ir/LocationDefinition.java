package com.tesseractid.platform.ir;

import com.fasterxml.jackson.annotation.JsonSubTypes;
import com.fasterxml.jackson.annotation.JsonTypeInfo;
import com.fasterxml.jackson.annotation.JsonTypeName;
import java.util.List;

@JsonTypeInfo(use = JsonTypeInfo.Id.NAME, property = "kind")
@JsonSubTypes({
  @JsonSubTypes.Type(LocationDefinition.IpRanges.class),
  @JsonSubTypes.Type(LocationDefinition.Countries.class),
  @JsonSubTypes.Type(Opaque.class)
})
public sealed interface LocationDefinition
    permits LocationDefinition.IpRanges, LocationDefinition.Countries, Opaque {
  @JsonTypeName("ipRanges")
  record IpRanges(List<String> cidrs, Boolean trusted) implements LocationDefinition {
    public IpRanges {
      cidrs = Checks.list(cidrs, "cidrs");
      cidrs.forEach(Checks::cidr);
      Checks.required(trusted, "trusted");
    }
  }

  @JsonTypeName("countries")
  record Countries(List<String> codes, Boolean includeUnknown) implements LocationDefinition {
    public Countries {
      codes = Checks.list(codes, "codes");
      codes.forEach(Checks::countryCode);
      Checks.required(includeUnknown, "includeUnknown");
    }
  }
}
