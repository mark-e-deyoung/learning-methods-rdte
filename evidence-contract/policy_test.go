package evidencecontract
import "testing"
func TestAuthorizationObservation(t *testing.T) {
	cases := []struct{name string; e Evidence; principal string; foreign bool; want Decision}{
		{"permit", Evidence{"observed", []string{"alpha"}}, "alpha", false, Permit},
		{"denied", Evidence{"observed", []string{"beta"}}, "alpha", false, Deny},
		{"explicit-empty", Evidence{"observed", []string{}}, "alpha", false, Deny},
		{"missing", Evidence{"observed", nil}, "alpha", false, Hold},
		{"unavailable", Evidence{"unavailable", nil}, "alpha", false, Hold},
		{"unavailable-with-cached-data", Evidence{"unavailable", []string{"alpha"}}, "alpha", false, Hold},
		{"malformed", Evidence{"malformed", []string{"alpha"}}, "alpha", false, Hold},
		{"unknown-state", Evidence{"other", []string{"alpha"}}, "alpha", false, Hold},
		{"foreign", Evidence{"observed", []string{"alpha"}}, "alpha", true, Deny},
		{"duplicate", Evidence{"observed", []string{"alpha","alpha"}}, "alpha", false, Hold},
		{"blank", Evidence{"observed", []string{""}}, "alpha", false, Hold},
		{"blank-principal", Evidence{"observed", []string{"alpha"}}, "", false, Hold},
		{"case-sensitive", Evidence{"observed", []string{"Alpha"}}, "alpha", false, Deny},
	}
	for _, c := range cases { t.Run(c.name, func(t *testing.T) {
		if got := Assess(c.e,c.principal,c.foreign); got != c.want {
			t.Fatalf("got %s want %s",got,c.want)
		}
	}) }
}
