import { useEffect, useState } from "react";
import { useNavigate } from "react-router-dom";
import Card from "../ui/Card";
import { dueDateToInput } from "../../lib/taskDates";

function MyTaskList() {
    const [tasks, setTasks] = useState([]);
    const [loading, setLoading] = useState(true);
    const [error, setError] = useState(null);
    const [needsLogin, setNeedsLogin] = useState(false);
    const navigate = useNavigate();

    useEffect(() => {
        const fetchTasks = async () => {
            const token = localStorage.getItem("accessToken");
            if (!token) {
                setTasks([]);
                setNeedsLogin(true);
                setLoading(false);
                return;
            }

            setNeedsLogin(false);
            setError(null);
            // Drop the previous list so an account switch never flashes old tasks.
            setTasks([]);
            setLoading(true);
            try {
                const response = await fetch(`${import.meta.env.VITE_API_URL}/users/me/tasks`, {
                    method: "GET",
                    headers: {
                        "Authorization": `Bearer ${token}`,
                        "Content-Type": "application/json",
                    },
                });

                if (response.ok) {
                    setTasks(await response.json());
                } else if (response.status === 401) {
                    setNeedsLogin(true);
                } else {
                    setError("Failed to fetch your tasks.");
                }
            } catch (err) {
                console.error("Error fetching tasks:", err);
                setError("Network error fetching your tasks.");
            } finally {
                setLoading(false);
            }
        };

        fetchTasks();
        window.addEventListener("auth-changed", fetchTasks);
        return () => window.removeEventListener("auth-changed", fetchTasks);
    }, []);

    return (
        <Card>
            <div className="border-b border-gray-100 px-5 py-4">
                <h2 className="text-lg font-semibold text-gray-900">My tasks</h2>
                <p className="mt-1 text-sm text-gray-500">
                    Active tasks assigned to you across your groups.
                </p>
            </div>

            {loading ? (
                <div className="px-5 py-4 text-sm text-gray-500">Loading tasks...</div>
            ) : error ? (
                <div className="px-5 py-4 text-sm text-red-600">{error}</div>
            ) : needsLogin ? (
                <div className="px-5 py-4 text-sm text-gray-500">
                    Log in to see your tasks.
                </div>
            ) : tasks.length === 0 ? (
                <div className="px-5 py-4 text-sm text-gray-500">
                    No active tasks assigned to you.
                </div>
            ) : (
                <ul className="divide-y divide-gray-100">
                    {tasks.map((task) => (
                        <li key={task.id}>
                            <button
                                type="button"
                                className="flex w-full items-center justify-between gap-3 px-5 py-3 text-left transition-colors hover:bg-gray-50"
                                onClick={() => navigate(`/groups/${task.group_id}/boards/${task.board_id}`)}
                            >
                                <span>
                                    <span className="block text-sm font-medium text-gray-900">
                                        {task.title}
                                    </span>
                                    <span className="mt-0.5 block text-xs text-gray-500">
                                        {task.group_name} / {task.board_title} / {task.list_title}
                                    </span>
                                </span>
                                <span className="shrink-0 text-xs text-gray-500">
                                    {dueDateToInput(task.due_date) || "—"}
                                </span>
                            </button>
                        </li>
                    ))}
                </ul>
            )}
        </Card>
    );
}

export default MyTaskList;
