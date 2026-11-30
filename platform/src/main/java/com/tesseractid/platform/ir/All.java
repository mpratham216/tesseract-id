package com.tesseractid.platform.ir;

import com.fasterxml.jackson.annotation.JsonSubTypes;
import com.fasterxml.jackson.annotation.JsonTypeInfo;
import com.fasterxml.jackson.annotation.JsonTypeName;

@JsonTypeInfo(use = JsonTypeInfo.Id.NAME, property = "kind")
@JsonSubTypes(@JsonSubTypes.Type(All.class))
@JsonTypeName("all")
public record All()
    implements UserMember,
        ApplicationMember,
        LocationMember,
        PlatformMember,
        ClientAppMember,
        TargetMember {}
