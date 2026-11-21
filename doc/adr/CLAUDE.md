# Writing ADRs

ADRs follow https://martinfowler.com/bliki/ArchitectureDecisionRecord.html, laid out like ADR-001: title, date, status, then Decision, Context, Alternatives considered, Consequences, and Confidence and when to revisit.

- **One architecture decision per ADR.** Leave out implementation choices (languages, porting, hosting provider, build tools, offline support, function names, file layout) unless they are the decision.
- **Current codebase.** Don't mention it unless it's a blocker for rejecting a choice. Don't state that one choice is easier than another because of historical decisions. Don't mention migration costs unless the cost is a real factor in the decision that the user brought up.
- **Every sentence earns its place.** No filler: nothing written because a section "should" have content, no lists padded to three, no speculative risks or unsupported claims. Check every technical claim is accurate.
- **Context** holds the motivations for the choice, including advantages of the chosen option. Don't attach them to an alternative.
- **Alternatives** are the serious ones, described fairly: what each offers (including its main advantage over the choice), then "Rejected:" and why.
- **Consequences** follow from this decision alone. They state facts, not instructions to the implementation.
- **Revisit triggers** are only things that would plausibly make us reverse the decision. Not an original reason going away, not an unlikely platform change, and don't prescribe what the future decision should be. One trigger is fine.
- **Status** is Proposed while under discussion. Once Accepted, don't edit an ADR: supersede it with a new one and link the two.
- Before proposing it for acceptance, get a fresh adversarial review against the article and these rules.
