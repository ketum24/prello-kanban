import { useEffect, useState } from "react";
import { useNavigate} from 'react-router-dom';

function UserGroupTable() {
    const [groups, setGroups] = useState([]);
    const [loading, setLoading] = useState(true);
    const [error, setError] = useState(null);
    const navigate = useNavigate();

    useEffect(() => {
        const fetchJoinedGroups = async () => {
            try {
                const token = localStorage.getItem('accessToken');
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
    }, []);

    if (loading) {
        return <div className="group-list-loading">Loading groups...</div>;
    }

    if (error) {
        return <div className="group-list-error">{error}</div>;
    }

    return (
        <div className="group-list-container">
            <h2>Joined Groups</h2>
            {groups.length === 0 ? (
                <p>No groups found. Create or join a group to get started!</p>
            ) : (
                <table className="group-list-table">
                    <thead>
                        <tr>
                            <th>#</th>
                            <th>Group Name</th>
                            <th>Description</th>
                            <th>Members</th>
                            <th>Actions</th>
                        </tr>
                    </thead>
                    <tbody>
                        {groups.map((group) => (
                            <tr key={group.id}>
                                <td>{group.id}</td>
                                <td><strong>{group.name}</strong></td>
                                <td>{group.description}</td>
                                <td>{group.members ? group.members.length : 0}</td>
                                <td>
                                    <button className="view-group-btn border-2 p-2 border-green-300 border-solid" onClick={() => navigate('/groups/' + group.id)}>
                                        View
                                    </button>
                                </td>
                            </tr>
                        ))}
                    </tbody>
                </table>
            )}
        </div>
    );
}

export default UserGroupTable;