
package spike.j2p;

import java.time.OffsetDateTime;
import com.fasterxml.jackson.annotation.JsonInclude;
import com.fasterxml.jackson.annotation.JsonProperty;
import com.fasterxml.jackson.annotation.JsonPropertyOrder;


/**
 * IdentityDoc
 * <p>
 * 
 * 
 */
@JsonInclude(JsonInclude.Include.NON_NULL)
@JsonPropertyOrder({
    "id",
    "observedAt",
    "nickname",
    "managerId",
    "middleName",
    "status",
    "riskScore",
    "principal"
})
public class Identity {

    /**
     * 
     * (Required)
     * 
     */
    @JsonProperty("id")
    private String id;
    /**
     * 
     * (Required)
     * 
     */
    @JsonProperty("observedAt")
    private OffsetDateTime observedAt;
    @JsonProperty("nickname")
    private String nickname;
    /**
     * 
     * (Required)
     * 
     */
    @JsonProperty("managerId")
    private String managerId;
    @JsonProperty("middleName")
    private String middleName;
    /**
     * 
     * (Required)
     * 
     */
    @JsonProperty("status")
    private Object status;
    @JsonProperty("riskScore")
    private Approximated riskScore;
    /**
     * 
     * (Required)
     * 
     */
    @JsonProperty("principal")
    private Object principal;

    /**
     * 
     * (Required)
     * 
     */
    @JsonProperty("id")
    public String getId() {
        return id;
    }

    /**
     * 
     * (Required)
     * 
     */
    @JsonProperty("id")
    public void setId(String id) {
        this.id = id;
    }

    /**
     * 
     * (Required)
     * 
     */
    @JsonProperty("observedAt")
    public OffsetDateTime getObservedAt() {
        return observedAt;
    }

    /**
     * 
     * (Required)
     * 
     */
    @JsonProperty("observedAt")
    public void setObservedAt(OffsetDateTime observedAt) {
        this.observedAt = observedAt;
    }

    @JsonProperty("nickname")
    public String getNickname() {
        return nickname;
    }

    @JsonProperty("nickname")
    public void setNickname(String nickname) {
        this.nickname = nickname;
    }

    /**
     * 
     * (Required)
     * 
     */
    @JsonProperty("managerId")
    public String getManagerId() {
        return managerId;
    }

    /**
     * 
     * (Required)
     * 
     */
    @JsonProperty("managerId")
    public void setManagerId(String managerId) {
        this.managerId = managerId;
    }

    @JsonProperty("middleName")
    public String getMiddleName() {
        return middleName;
    }

    @JsonProperty("middleName")
    public void setMiddleName(String middleName) {
        this.middleName = middleName;
    }

    /**
     * 
     * (Required)
     * 
     */
    @JsonProperty("status")
    public Object getStatus() {
        return status;
    }

    /**
     * 
     * (Required)
     * 
     */
    @JsonProperty("status")
    public void setStatus(Object status) {
        this.status = status;
    }

    @JsonProperty("riskScore")
    public Approximated getRiskScore() {
        return riskScore;
    }

    @JsonProperty("riskScore")
    public void setRiskScore(Approximated riskScore) {
        this.riskScore = riskScore;
    }

    /**
     * 
     * (Required)
     * 
     */
    @JsonProperty("principal")
    public Object getPrincipal() {
        return principal;
    }

    /**
     * 
     * (Required)
     * 
     */
    @JsonProperty("principal")
    public void setPrincipal(Object principal) {
        this.principal = principal;
    }

    @Override
    public String toString() {
        StringBuilder sb = new StringBuilder();
        sb.append(Identity.class.getName()).append('@').append(Integer.toHexString(System.identityHashCode(this))).append('[');
        sb.append("id");
        sb.append('=');
        sb.append(((this.id == null)?"<null>":this.id));
        sb.append(',');
        sb.append("observedAt");
        sb.append('=');
        sb.append(((this.observedAt == null)?"<null>":this.observedAt));
        sb.append(',');
        sb.append("nickname");
        sb.append('=');
        sb.append(((this.nickname == null)?"<null>":this.nickname));
        sb.append(',');
        sb.append("managerId");
        sb.append('=');
        sb.append(((this.managerId == null)?"<null>":this.managerId));
        sb.append(',');
        sb.append("middleName");
        sb.append('=');
        sb.append(((this.middleName == null)?"<null>":this.middleName));
        sb.append(',');
        sb.append("status");
        sb.append('=');
        sb.append(((this.status == null)?"<null>":this.status));
        sb.append(',');
        sb.append("riskScore");
        sb.append('=');
        sb.append(((this.riskScore == null)?"<null>":this.riskScore));
        sb.append(',');
        sb.append("principal");
        sb.append('=');
        sb.append(((this.principal == null)?"<null>":this.principal));
        sb.append(',');
        if (sb.charAt((sb.length()- 1)) == ',') {
            sb.setCharAt((sb.length()- 1), ']');
        } else {
            sb.append(']');
        }
        return sb.toString();
    }

    @Override
    public int hashCode() {
        int result = 1;
        result = ((result* 31)+((this.principal == null)? 0 :this.principal.hashCode()));
        result = ((result* 31)+((this.observedAt == null)? 0 :this.observedAt.hashCode()));
        result = ((result* 31)+((this.nickname == null)? 0 :this.nickname.hashCode()));
        result = ((result* 31)+((this.middleName == null)? 0 :this.middleName.hashCode()));
        result = ((result* 31)+((this.id == null)? 0 :this.id.hashCode()));
        result = ((result* 31)+((this.managerId == null)? 0 :this.managerId.hashCode()));
        result = ((result* 31)+((this.riskScore == null)? 0 :this.riskScore.hashCode()));
        result = ((result* 31)+((this.status == null)? 0 :this.status.hashCode()));
        return result;
    }

    @Override
    public boolean equals(Object other) {
        if (other == this) {
            return true;
        }
        if ((other instanceof Identity) == false) {
            return false;
        }
        Identity rhs = ((Identity) other);
        return (((((((((this.principal == rhs.principal)||((this.principal!= null)&&this.principal.equals(rhs.principal)))&&((this.observedAt == rhs.observedAt)||((this.observedAt!= null)&&this.observedAt.equals(rhs.observedAt))))&&((this.nickname == rhs.nickname)||((this.nickname!= null)&&this.nickname.equals(rhs.nickname))))&&((this.middleName == rhs.middleName)||((this.middleName!= null)&&this.middleName.equals(rhs.middleName))))&&((this.id == rhs.id)||((this.id!= null)&&this.id.equals(rhs.id))))&&((this.managerId == rhs.managerId)||((this.managerId!= null)&&this.managerId.equals(rhs.managerId))))&&((this.riskScore == rhs.riskScore)||((this.riskScore!= null)&&this.riskScore.equals(rhs.riskScore))))&&((this.status == rhs.status)||((this.status!= null)&&this.status.equals(rhs.status))));
    }

}
