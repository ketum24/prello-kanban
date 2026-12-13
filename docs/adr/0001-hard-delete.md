# Hard-delete users, groups, lists and tasks

Prello deletes rows outright; there is no soft-delete flag, trash or undo. A soft-delete design was considered because account deletion removes a person while groups and tasks outlive them, but rejected: it would add a `deleted_at` filter to every query in the app and Prello has no audit or compliance requirement. The consequences are accepted: usernames and emails become free to register again, and no history of a deleted user remains beyond tasks whose authorship reads "Deleted user".

## Considered Options

- **Soft delete (`deleted_at` on every table)** — preserved history, but every read path in `crud.py` and every query would need filtering, and invites/membership checks would have to treat deleted rows specially. Too much surface for a small team app.
- **Tombstone rows for deleted users** — kept the username, but kept credentials-adjacent data alive and required filtering users out of rosters, assignee lists and invites.
