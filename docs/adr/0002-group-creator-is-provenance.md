# Group creator is provenance, not authority

`Group.created_by_id` records who created a group and nothing more: it grants no permissions. All authority inside a group comes from `Member.role == "admin"`. The alternative — treating the creator as an implicit owner — was rejected because it creates a second source of authority that can disagree with the roster (for example after a creator is demoted or leaves), and every permission check would have to consult both. On account deletion the creator field is reassigned to a successor admin so provenance stays meaningful.

## Considered Options

- **Creator as owner** — simple mental model, but two authorities to reconcile and no way to hand over ownership without changing the creator field.
- **Drop `created_by_id` entirely** — removes the ambiguity, but loses the useful "who started this group" record.
