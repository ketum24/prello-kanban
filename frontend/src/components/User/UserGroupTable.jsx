import { useEffect, useState } from "react";
import { useNavigate} from 'react-router-dom';
import Card from "../ui/Card";
import Button from "../ui/Button";

function UserGroupTable() {
    const [groups, setGroups] = useState([]);
    const [loading, setLoading] = useState(true);
    const [error, setError] = useState(null);
    const [needsLogin, setNeedsLogin] = useState(false);
    const navigate = useNavigate();

    useEffect(() => {
        const fetchJoinedGroups = async () => {
            const token = localStorage.getItem('accessToken');
            if (!token) {
                setNeedsLogin(true);
                setLoading(false);
                return;
            }

            setNeedsLogin(false);
            setError(null);
            try {
                const response = await fetch(`${import.meta.env.VITE_API_URL}/groups`, {
                    method: 'GET',
                    headers: {
                        'Authorization': `Bearer ${token}`,
                        'Content-Type': 'application/json'
                    }
                });

                if (response.ok) {
                    const data = await response.json();
                    setGroups(data);
                } else {
                    setError("Failed to fetch joined groups.");
                }
            } catch (err) {
                console.error("Error fetching groups:", err);
                setError("Network error fetching groups.");
            } finally {
                setLoading(false);
            }
        };

        fetchJoinedGroups();
        window.addEventListener('auth-changed', fetchJoinedGroups);
        return () => window.removeEventListener('auth-changed', fetchJoinedGroups);
    }, []);

    if (loading) {
        return <div className="text-sm text-gray-500">Loading groups...</div>;
    }

    if (error) {
        return <div className="text-sm text-red-600">{error}</div>;
    }

    if (needsLogin) {
        return (
            <div className="mt-4 rounded-xl border border-dashed border-gray-300 p-8 text-center text-sm text-gray-500">
                Log in to see your groups.
            </div>
        );
    }

    return (
        <div>
            <div className="flex items-center justify-between">
                <h2 className="text-lg font-semibold text-gray-900">Joined groups</h2>
                <span className="text-sm text-gray-500">{groups.length} total</span>
            </div>

            {groups.length === 0 ? (
                <div className="mt-4 rounded-xl border border-dashed border-gray-300 p-8 text-center text-sm text-gray-500">
                    No groups found. Create or join a group to get started!
                </div>
            ) : (
                <div className="mt-4 grid gap-4 sm:grid-cols-2 lg:grid-cols-3">
                    {groups.map((group) => (
                        <Card key={group.id} className="flex flex-col justify-between p-5">
                            <div>
                                <div className="flex items-start justify-between gap-3">
                                    <h3 className="text-base font-semibold text-gray-900">{group.name}</h3>
                                    <span className="shrink-0 rounded-full bg-blue-50 px-2 py-1 text-xs font-medium text-blue-700">
                                        {group.members ? group.members.length : 0} members
                                    </span>
                                </div>
                                <p className="mt-2 line-clamp-2 text-sm text-gray-600">{group.description}</p>
                            </div>
                            <Button className="mt-5 w-full" onClick={() => navigate('/groups/' + group.id)}>
                                View group
                            </Button>
                        </Card>
                    ))}
                </div>
            )}
        </div>
    );
}

export default UserGroupTable;
