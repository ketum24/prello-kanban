import { useEffect, useState } from "react"
import Input from "../ui/Input";
import Button from "../ui/Button";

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
    const [members, setMembers] = useState([]);
    const [membersLoading, setMembersLoading] = useState(Boolean(groupId));

    useEffect(() => {
        if (!groupId) return;

        const controller = new AbortController();

        const fetchMembers = async () => {
            try {
                const token = localStorage.getItem("accessToken");
                const response = await fetch(`${import.meta.env.VITE_API_URL}/groups/${groupId}/members`, {
                    method: "GET",
                    headers: {
                        "Authorization": `Bearer ${token}`,
                    },
                    signal: controller.signal,
                });

                if (response.ok) {
                    setMembers(await response.json());
                }
            } catch (error) {
                if (error.name !== "AbortError") {
                    console.error("Error loading members:", error);
                }
            } finally {
                if (!controller.signal.aborted) {
                    setMembersLoading(false);
                }
            }
        };

        fetchMembers();

        return () => controller.abort();
    }, [groupId]);

    const handleSubmit = async (e) => {
        e.preventDefault();
        if (!listId) return;

        const token = localStorage.getItem("accessToken");

        const newTask = {
            title,
            description,
            list_id: Number(listId),
            assigned_to_id: assignedToId === "" ? null : Number(assignedToId),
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
        <form onSubmit={handleSubmit} className="space-y-4">
            <div>
                <label htmlFor="task-title" className="mb-1 block text-sm font-medium text-gray-700">Title</label>
                <Input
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
                <small className="mt-1 block text-xs text-gray-500">
                    5-50 characters. Letters, numbers, spaces and commas only.
                </small>
            </div>

            <div>
                <label htmlFor="task-description" className="mb-1 block text-sm font-medium text-gray-700">Description</label>
                <textarea
                    id="task-description"
                    className="w-full rounded-lg border border-gray-300 bg-white px-3 py-2 text-sm text-gray-900 placeholder:text-gray-400 focus:border-blue-500 focus:outline-none focus:ring-2 focus:ring-blue-200"
                    placeholder="Enter task description"
                    value={description}
                    onChange={(e) => setDescription(e.target.value)}
                    minLength={5}
                    maxLength={250}
                    pattern="[A-Za-z0-9,.? ]+"
                    title="5-250 characters: letters, numbers, spaces and periods/question marks only"
                    rows={3}
                    required
                />
                <small className="mt-1 block text-xs text-gray-500">
                    5-250 characters. No apostrophes, hyphens or line breaks.
                </small>
            </div>

            <div>
                <label htmlFor="task-assignee" className="mb-1 block text-sm font-medium text-gray-700">Assignee</label>
                <select
                    id="task-assignee"
                    className="w-full rounded-lg border border-gray-300 bg-white px-3 py-2 text-sm text-gray-900 focus:border-blue-500 focus:outline-none focus:ring-2 focus:ring-blue-200 disabled:bg-gray-50 disabled:text-gray-400"
                    value={assignedToId}
                    onChange={(e) => setAssignedToId(e.target.value)}
                    disabled={membersLoading}
                >
                    <option value="">Unassigned</option>
                    {members.map((member) => (
                        <option key={member.user_id} value={member.user_id}>
                            {member.username}
                        </option>
                    ))}
                </select>
            </div>

            <Button type="submit" className="w-full">Create Task</Button>
        </form>
    );
}


export default CreateTaskForm;
