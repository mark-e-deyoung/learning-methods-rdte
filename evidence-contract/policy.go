package evidencecontract

// Evidence is a typed observation of an authorization policy. An unavailable
// or malformed observation never means that a principal is known to be denied.
type Evidence struct {
	State string
	Principals []string
}
type Decision string
const (
	Hold Decision = "HOLD"
	Permit Decision = "PERMIT"
	Deny Decision = "DENY"
)
func Assess(e Evidence, principal string, foreign bool) Decision {
	if e.State != "observed" || e.Principals == nil || principal == "" {
		return Hold
	}
	seen := map[string]bool{}
	for _, p := range e.Principals {
		if p == "" || seen[p] { return Hold }
		seen[p] = true
	}
	if foreign || !seen[principal] { return Deny }
	return Permit
}
