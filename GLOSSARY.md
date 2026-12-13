# Prello

A kanban workspace for small teams: **Users** join **Groups**, **Groups** contain **Boards**, **Boards** contain **Lists**, and **Lists** contain **Tasks**.

## Language

**User**:
A person with a Prello account and login credentials.
_Avoid_: Account, person

**Group**:
A shared workspace with a roster of **Members** and one or more **Boards**. Authority inside a Group belongs only to its **Group admins**.
_Avoid_: Team, project, workspace

**Group creator**:
The **User** recorded as having created a **Group**. Provenance only — it grants no authority.
_Avoid_: Owner, founder

**Group admin**:
A **Member** whose role is `admin`; the only **Role** that can administer a **Group**.
_Avoid_: Owner, manager

**Member**:
A **User**'s participation in a **Group**, carrying exactly one **Role**.
_Avoid_: Participant, user

**Role**:
One of `admin`, `member` or `viewer`, held by a **Member**.
_Avoid_: Permission level, access type

**Viewer**:
A **Member** with read-only access to the **Group** and its **Boards**.
_Avoid_: Guest, observer

**Board**:
A **Group**'s kanban surface, holding an ordered set of **Lists**.
_Avoid_: Project, panel

**List**:
An ordered column of **Tasks** within a **Board**.
_Avoid_: Column, bucket

**Task**:
A unit of work in a **List**, optionally assigned to one **Member** and optionally completed.
_Avoid_: Card, item, ticket

**Assignee**:
The **Member** a **Task** is assigned to.
_Avoid_: Owner, responsible party

**Completed task**:
A **Task** that has been marked complete; it can be reopened.
_Avoid_: Done task, closed task

**Deleted user**:
The former creator of a **Task** whose **User** account has been deleted; authorship of the task is kept as "Deleted user".
_Avoid_: Anonymous, unknown
