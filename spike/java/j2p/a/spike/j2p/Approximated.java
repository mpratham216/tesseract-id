
package spike.j2p;

import com.fasterxml.jackson.annotation.JsonInclude;
import com.fasterxml.jackson.annotation.JsonProperty;
import com.fasterxml.jackson.annotation.JsonPropertyOrder;

@JsonInclude(JsonInclude.Include.NON_NULL)
@JsonPropertyOrder({
    "value",
    "approximated",
    "basis"
})
public class Approximated {

    /**
     * 
     * (Required)
     * 
     */
    @JsonProperty("value")
    private Double value;
    /**
     * 
     * (Required)
     * 
     */
    @JsonProperty("approximated")
    private Object approximated;
    /**
     * 
     * (Required)
     * 
     */
    @JsonProperty("basis")
    private String basis;

    /**
     * 
     * (Required)
     * 
     */
    @JsonProperty("value")
    public Double getValue() {
        return value;
    }

    /**
     * 
     * (Required)
     * 
     */
    @JsonProperty("value")
    public void setValue(Double value) {
        this.value = value;
    }

    /**
     * 
     * (Required)
     * 
     */
    @JsonProperty("approximated")
    public Object getApproximated() {
        return approximated;
    }

    /**
     * 
     * (Required)
     * 
     */
    @JsonProperty("approximated")
    public void setApproximated(Object approximated) {
        this.approximated = approximated;
    }

    /**
     * 
     * (Required)
     * 
     */
    @JsonProperty("basis")
    public String getBasis() {
        return basis;
    }

    /**
     * 
     * (Required)
     * 
     */
    @JsonProperty("basis")
    public void setBasis(String basis) {
        this.basis = basis;
    }

    @Override
    public String toString() {
        StringBuilder sb = new StringBuilder();
        sb.append(Approximated.class.getName()).append('@').append(Integer.toHexString(System.identityHashCode(this))).append('[');
        sb.append("value");
        sb.append('=');
        sb.append(((this.value == null)?"<null>":this.value));
        sb.append(',');
        sb.append("approximated");
        sb.append('=');
        sb.append(((this.approximated == null)?"<null>":this.approximated));
        sb.append(',');
        sb.append("basis");
        sb.append('=');
        sb.append(((this.basis == null)?"<null>":this.basis));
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
        result = ((result* 31)+((this.basis == null)? 0 :this.basis.hashCode()));
        result = ((result* 31)+((this.value == null)? 0 :this.value.hashCode()));
        result = ((result* 31)+((this.approximated == null)? 0 :this.approximated.hashCode()));
        return result;
    }

    @Override
    public boolean equals(Object other) {
        if (other == this) {
            return true;
        }
        if ((other instanceof Approximated) == false) {
            return false;
        }
        Approximated rhs = ((Approximated) other);
        return ((((this.basis == rhs.basis)||((this.basis!= null)&&this.basis.equals(rhs.basis)))&&((this.value == rhs.value)||((this.value!= null)&&this.value.equals(rhs.value))))&&((this.approximated == rhs.approximated)||((this.approximated!= null)&&this.approximated.equals(rhs.approximated))));
    }

}
