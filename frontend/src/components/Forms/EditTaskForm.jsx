import { useState } from "react";
import Button from "../ui/Button";
import ConfirmDialog from "../ui/ConfirmDialog";
import TaskFields from "./TaskFields";
import { dateInputToPayload, dueDateToInput } from "../../lib/taskDates";
import { formatError } from "../../lib/errors";

function EditTaskForm({ task, listId, groupId, canDelete, onSuccess, onDeleted }) {
    const [title, setTitle] = useState(task.title ?? "");
    const [description, setDescription] = useState(task.description ?? "");
    const [assignedToId, setAssignedToId] = useState(
        task.assigned_to_id == null ? "" : String(task.assigned_to_id)
    );
    const [dueDate, setDueDate] = useState(dueDateToInput(task.due_date));
    const [completed, setCompleted] = useState(Boolean(task.completed_at));
    const [initialCompleted] = useState(Boolean(task.completed_at));
    const [saving, setSaving] = useState(false);
    const [confirmingDelete, setConfirmingDelete] = useState(false);
    const [deleting, setDeleting] = useState(false);

    const handleSubmit = async (e) => {
        e.preventDefault();
        if (!listId) return;

        const token = localStorage.getItem("accessToken");
        const payload = {
            title,
            description,
            assigned_to_id: assignedToId === "" ? null : Number(assignedToId),
            due_date: dateInputToPayload(dueDate),
        };

        // Only re-stamp completion when the checkbox actually changed, so
        // editing other fields keeps the original completion time.
        if (completed !== initialCompleted) {
            payload.completed_at = completed ? new Date().toISOString() : null;
        }

        setSaving(true);
        try {
            const response = await fetch(`${import.meta.env.VITE_API_URL}/lists/${listId}/tasks/${task.id}`, {
                method: "PATCH",
                headers: {
                    "Authorization": `Bearer ${token}`,
                    "Content-Type": "application/json",
                },
                body: JSON.stringify(payload),
            });
            if (response.ok) {
                const data = await response.json();
                if (onSuccess) onSuccess(data);
                return data;
            }
            const errorData = await response.json().catch(() => null);
            alert(formatError(errorData?.detail, "Error saving task"));
        } catch (error) {
            console.error("Error:", error);
        } finally {
            setSaving(false);
        }
    };

    const handleDelete = async () => {
        const token = localStorage.getItem("accessToken");

        setDeleting(true);
        try {
            const response = await fetch(`${import.meta.env.VITE_API_URL}/lists/${listId}/tasks/${task.id}`, {
                method: "DELETE",
                headers: {
                    "Authorization": `Bearer ${token}`,
                },
            });
            if (response.ok) {
                setConfirmingDelete(false);
                if (onDeleted) onDeleted(task);
                return;
            }
            const errorData = await response.json().catch(() => null);
            alert(formatError(errorData?.detail, "Error deleting task"));
        } catch (error) {
            console.error("Error:", error);
        } finally {
            setDeleting(false);
        }
    };

    return (
        <>
            <form onSubmit={handleSubmit} className="space-y-4">
                <TaskFields
                    groupId={groupId}
                    idPrefix="edit-task"
                    title={title}
                    onTitleChange={setTitle}
                    description={description}
                    onDescriptionChange={setDescription}
                    assignedToId={assignedToId}
                    onAssignedToIdChange={setAssignedToId}
                    dueDate={dueDate}
                    onDueDateChange={setDueDate}
                    completed={completed}
                    onCompletedChange={setCompleted}
                />

                <div className="flex items-center justify-between gap-2">
                    {canDelete ? (
                        <Button
                            variant="danger"
                            onClick={() => setConfirmingDelete(true)}
                            disabled={saving || deleting}
                        >
                            Delete task
                        </Button>
                    ) : (
                        <span />
                    )}
                    <Button type="submit" disabled={saving || deleting}>
                        {saving ? "Saving..." : "Save changes"}
                    </Button>
                </div>
            </form>

            {confirmingDelete && (
                <ConfirmDialog
                    title="Delete task"
                    message={`Delete "${task.title}"? This cannot be undone.`}
                    pending={deleting}
                    onConfirm={handleDelete}
                    onClose={() => setConfirmingDelete(false)}
                />
            )}
        </>
    );
}

export default EditTaskForm;
