import { useState } from "react"
import Button from "../ui/Button";
import TaskFields from "./TaskFields";
import { dateInputToPayload } from "../../lib/taskDates";

// Mirrors app/schemas/task.py so the browser blocks what the API would reject:
// title   5-50 chars, letters/numbers/spaces/commas
// description 5-250 chars, letters/numbers/spaces/commas/periods/question marks

const formatError = (detail, fallback) => {
    if (typeof detail === "string") return detail;
    if (detail) return JSON.stringify(detail);
    return fallback;
};

function CreateTaskForm({ onSuccess, listId, groupId }) {
    const [title, setTitle] = useState("");
    const [description, setDescription] = useState("");
    const [assignedToId, setAssignedToId] = useState("");
    const [dueDate, setDueDate] = useState("");

    const handleSubmit = async (e) => {
        e.preventDefault();
        if (!listId) return;

        const token = localStorage.getItem("accessToken");

        const newTask = {
            title,
            description,
            list_id: Number(listId),
            assigned_to_id: assignedToId === "" ? null : Number(assignedToId),
            due_date: dateInputToPayload(dueDate),
        };

        try {
            const response = await fetch(`${import.meta.env.VITE_API_URL}/lists/${listId}/tasks`, {
                method: "POST",
                headers: {
                    "Authorization": `Bearer ${token}`,
                    "Content-Type": "application/json",
                },
                body: JSON.stringify(newTask),
            });
            if (response.ok) {
                const data = await response.json();
                setTitle("");
                setDescription("");
                setAssignedToId("");
                setDueDate("");
                if (onSuccess) onSuccess(data);
                return data;
            } else {
                const errorData = await response.json().catch(() => null);
                alert(formatError(errorData?.detail, "Error creating task"));
            }
        } catch (error) {
            console.error("Error:", error);
        }
    };

    return (
        <form onSubmit={handleSubmit} className="space-y-4">
            <TaskFields
                groupId={groupId}
                idPrefix="create-task"
                title={title}
                onTitleChange={setTitle}
                description={description}
                onDescriptionChange={setDescription}
                assignedToId={assignedToId}
                onAssignedToIdChange={setAssignedToId}
                dueDate={dueDate}
                onDueDateChange={setDueDate}
            />

            <Button type="submit" className="w-full">Create Task</Button>
        </form>
    );
}


export default CreateTaskForm;
