import { useEffect, useState, } from "react";
import { useParams, useNavigate } from 'react-router-dom';

function GroupDetail() {
    const { group_id } = useParams();
    const [isAdmin, setIsAdmin] = useState(false);
    const [boards, setBoards] = useState([]);
    const [loading, setLoading] = useState(true);
    const [error, setError] = useState(null);
    const navigate = useNavigate();

    useEffect(() => {
        const fetchRoleAndBoards = async () => {
            /* FETCH MEMBER GROUP ROLE */ 
            
            try {
                const token = localStorage.getItem('accessToken');
                const response = await fetch(`${import.meta.env.VITE_API_URL}/groups/${group_id}/members/me`, {
                    method: 'GET',
                    headers: {
                        'Authorization': `Bearer ${token}`,
                        'Content-Type': 'application/json'
                    }
                });
                if (response.ok) {
                    const data = await response.json();
                    if (data.role === "admin") {
                        setIsAdmin(true)
                    }
                    
                } else {
                    setError("Failed to fetch group role.");
                }
            } catch (err) {
                console.error("Error fetching role:", err);
                setError("Network error fetching role.");
            } finally {
                setLoading(false);
            } 
            
            /* FETCH BOARDS*/
            try {
                const token = localStorage.getItem('accessToken');
                const response2 = await fetch(`${import.meta.env.VITE_API_URL}/groups/${group_id}/boards`, {
                    method: 'GET',
                    headers: {
                        'Authorization': `Bearer ${token}`,
                        'Content-Type': 'application/json'
                    }
                });
                if (response2.ok) {
                    const data = await response2.json();
                    setBoards(data);
                } else {
                    setError("Failed to fetch boards.");
                }
            } catch (err) {
                console.error("Error fetching boards:", err);
                setError("Network error fetching boards.");
            } finally {
                setLoading(false);
            }
        };

        fetchRoleAndBoards();
    }, []);

    if (loading) {
        return <div className="board-list-loading">Loading boards...</div>;
    }

    if (error) {
        return <div className="board-list-error">{error}</div>;
    }

    return (
        <div className="board-list-container">
            <h2>Boards</h2>
            {boards.length === 0 ? (
                <p>No boards found.</p>
            ) : (
                <table className="board-list-table">
                    <thead>
                        <tr>
                            <th>#</th>
                            <th>Board Title</th>
                            <th>Actions</th>
                        </tr>
                    </thead>
                    <tbody>
                        {boards.map((board) => (
                            <tr key={board.id}>
                                <td>{board.id}</td>
                                <td><strong>{board.title}</strong></td>
                                <td>
                                    <button className="view-board-btn" onClick={() => navigate('/boards/' + board.id)}>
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


export default GroupDetail