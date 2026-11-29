import { useState } from "react"

// Mirrors app/schemas/task.py so the browser blocks what the API would reject:
// title   5-50 chars, letters/numbers/spaces/commas
// description 5-250 chars, letters/numbers/spaces/commas/periods/question marks

const formatError = (detail, fallback) => {
    if (typeof detail === "string") return detail;
    if (detail) return JSON.stringify(detail);
    return fallback;
};

function CreateTaskForm({ onSuccess, listId }) {
    const [title, setTitle] = useState("");
    const [description, setDescription] = useState("");

    const handleSubmit = async (e) => {
        e.preventDefault();
        if (!listId) return;

        const token = localStorage.getItem("accessToken");

        const newTask = {
            title,
            description,
            list_id: Number(listId),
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
        <form onSubmit={handleSubmit} className="create-task-form">
            <label htmlFor="task-title"><b>Title</b></label>
            <input
                id="task-title"
                type="text"
                placeholder="Enter task title"
                value={title}
                onChange={(e) => setTitle(e.target.value)}
                minLength={5}
                maxLength={50}
                pattern="[A-Za-z0-9, ]+"
                title="5-50 characters: letters, numbers, spaces and commas only"
                required
            />
            <small className="block text-xs text-gray-500 mb-2">
                5-50 characters. Letters, numbers, spaces and commas only.
            </small>

            <label htmlFor="task-description"><b>Description</b></label>
            <textarea
                id="task-description"
                placeholder="Enter task description"
                value={description}
                onChange={(e) => setDescription(e.target.value)}
                minLength={5}
                maxLength={250}
                pattern="[A-Za-z0-9,.? ]+"
                title="5-250 characters: letters, numbers, spaces, commas, periods and question marks only"
                required
            />
            <small className="block text-xs text-gray-500 mb-2">
                5-250 characters. No apostrophes, hyphens or line breaks.
            </small>

            <button type="submit">Create Task</button>
        </form>
    );
}


export default CreateTaskForm;
